# Copyright 2004-2026 Tom Rothamel <pytom@bishoujo.us>
#
# Genehmigung wird hiermit kostenlos jeder Person erteilt, die eine Kopie
# dieser Software und der zugehörigen Dokumentationsdateien (die „Software“)
# erhält, um ohne Einschränkung mit der Software zu handeln, einschließlich
# der Rechte zur Nutzung, zum Kopieren, Ändern, Zusammenführen, Veröffentlichen,
# Verteilen, Unterlizenzieren und/oder Verkaufen von Kopien der Software,
# vorbehaltlich der folgenden Bedingungen:
#
# Der obige Urheberrechtsvermerk und dieser Genehmigungsvermerk müssen in
# allen Kopien oder wesentlichen Teilen der Software enthalten sein.
#
# DIE SOFTWARE WIRD „WIE BESEHEN“ BEREITGESTELLT, OHNE JEGLICHE AUSDRÜCKLICHE
# ODER STILLSCHWEIGENDE GEWÄHRLEISTUNG, EINSCHLIESSLICH ABER NICHT BESCHRÄNKT
# AUF DIE GEWÄHRLEISTUNG DER MARKTGÄNGIGKEIT, DER EIGNUNG FÜR EINEN
# BESTIMMTEN ZWECK UND DER NICHTVERLETZUNG VON RECHTEN DRITTER. IN KEINEM
# FALL HAFTEN DIE AUTOREN ODER URHEBERRECHTSINHABER FÜR ANSPRÜCHE, SCHÄDEN
# ODER SONSTIGE HAFTUNG.

from __future__ import division, absolute_import, with_statement, print_function, unicode_literals
from renpy.compat import PY2, basestring, bchr, bord, chr, open, pystr, range, round, str, tobytes, unicode  # *

from itertools import chain as _chain

import renpy


class Parameter(object):
    """
    Der Standardwert (falls vorhanden) dieser Parameterklasse ist ein String,
    der zum eigentlichen Standardwert ausgewertet werden kann. So arbeiten die
    meisten Ren'Py-Callables (Labels, direkt über die `transform`-Anweisung
    definierte Transforms sowie Screens), bei denen der Wert beim Aufruf berechnet wird.
    """

    __slots__ = (
        "name",
        "kind",
        "default",
    )

    POSITIONAL_ONLY, POSITIONAL_OR_KEYWORD, VAR_POSITIONAL, KEYWORD_ONLY, VAR_KEYWORD = range(5)

    empty = None

    def __init__(self, name, kind, *, default=empty):
        self.name = name
        self.kind = kind
        self.default = default

    @property
    def has_default(self):
        return self.default is not self.empty

    def default_value(self, locals=None, globals=None):
        return renpy.python.py_eval(self.default, locals=locals, globals=globals)

    def replace(self, **kwargs):
        d = dict(name=self.name, kind=self.kind, default=self.default)
        d.update(kwargs)
        return type(self)(**d)

    def __str__(self):
        kind = self.kind
        formatted = self.name

        if kind == self.VAR_POSITIONAL:
            formatted = "*" + formatted
        elif kind == self.VAR_KEYWORD:
            formatted = "**" + formatted
        elif self.default is not self.empty:
            formatted += "=" + self.default  # type: ignore

        return formatted

    def __repr__(self):
        return "<Parameter {}>".format(self)

    def __eq__(self, other):
        return (self is other) or (
            isinstance(other, Parameter)
            and (self.name == other.name)
            and (self.kind == other.kind)
            and (self.default == other.default)
        )


class ValuedParameter(Parameter):
    """
    Python-nähere Parametervariante, bei der `default` bereits das fertige,
    ausgewertete Objekt ist.
    """

    __slots__ = ()

    class empty:
        pass  # Singleton, sollte picklable sein

    def __init__(self, name, kind, *, default=empty):
        # Neu definiert, um den Standardwert von `default` zu ändern.
        super(ValuedParameter, self).__init__(name, kind, default=default)

    def default_value(self, *args, **kwargs):
        return self.default

    def __str__(self):
        kind = self.kind
        formatted = self.name

        if kind == self.VAR_POSITIONAL:
            formatted = "*" + formatted
        elif kind == self.VAR_KEYWORD:
            formatted = "**" + formatted
        elif self.default is not self.empty:
            formatted = "{}={!r}".format(formatted, self.default)

        return formatted


class Signature(object):
    """
    Speichert Parameterinformationen (für ein Label, einen Screen, ATL …).
    Schnittstelle weitgehend analog zu `inspect.Signature`.
    """

    __slots__ = ("parameters",)

    def __init__(self, parameters=None):
        if parameters is None:
            self.parameters = {}
        else:
            self.parameters = {param.name: param for param in parameters}

    @staticmethod
    def legacy_params(parameters, positional, extrapos, extrakw, last_posonly=None, first_kwonly=None):
        """
        Erzeugt eine Liste von `Parameter`-Objekten aus dem alten Parameterformat.

        `parameters`: Liste von `(name, default)`-Paaren (`default=None` für Pflicht-,
        String für optionale Parameter).
        `positional`: Liste der Parameter-Namen, die positional-only oder
        positional-or-keyword sind.
        `extrapos`: None oder Name des Parameters für zusätzliche Positionsargumente (`*args`).
        `extrakw`: None oder Name des Parameters für zusätzliche Keyword-Argumente (`**kwargs`).
        `last_posonly`: Name des letzten reinen Positions-Parameters.
        `first_kwonly`: Name des ersten reinen Keyword-Parameters.
        """

        pars = []
        posonly_found = last_posonly is None
        now_kw_only = False

        # Historischer Sonderfall in atl.py.
        if (not parameters) and positional:
            parameters = [(name, Parameter.empty) for name in positional]

        for name, default in parameters:
            if name == first_kwonly:
                now_kw_only = True
                if extrapos is not None:
                    pars.append(Parameter(extrapos, Parameter.VAR_POSITIONAL))

            if now_kw_only:
                kind = Parameter.KEYWORD_ONLY
            elif not posonly_found:
                kind = Parameter.POSITIONAL_ONLY
            else:
                kind = Parameter.POSITIONAL_OR_KEYWORD

            pars.append(Parameter(name, kind, default=default or Parameter.empty))

            if name == last_posonly:
                posonly_found = True

        if (not now_kw_only) and (extrapos is not None):
            pars.append(Parameter(extrapos, Parameter.VAR_POSITIONAL))

        if extrakw is not None:
            pars.append(Parameter(extrakw, Parameter.VAR_KEYWORD))

        return pars

    def __setstate__(self, state):
        if isinstance(state, dict):
            # Legacy-Zustand
            positional_only = state.get("positional_only", [])
            last_posonly = positional_only[-1][0] if positional_only else None
            keyword_only = state.get("keyword_only", [])
            first_kwonly = keyword_only[0][0] if keyword_only else None
            self.__init__(
                self.legacy_params(
                    state["parameters"],
                    state["positional"],
                    state["extrapos"],
                    state["extrakw"],
                    last_posonly,
                    first_kwonly,
                )
            )
        else:
            # Standardverhalten unter Python 3 (schneller und PY2-kompatibel als super()).
            self.parameters = state[1]["parameters"]

    def apply_defaults(self, mapp, scope=None):
        """
        Mutiert das Scope-Mapping nach dem Binding in-place und ergänzt die
        ausgewerteten Standardwerte fehlender Parameter.

        Die Auswertung erfolgt lazy: Bereits übergebene Parameter werden nicht
        berechnet.
        """
        # Angelehnt an inspect.BoundArguments.apply_defaults, aber in-place
        # optimiert (Reihenfolge egal -> ca. 5x kürzere Laufzeit).
        for name, param in self.parameters.items():
            if name not in mapp:
                if param.has_default:
                    val = param.default_value(locals=scope)
                elif param.kind == param.VAR_POSITIONAL:
                    val = ()
                elif param.kind == param.VAR_KEYWORD:
                    val = renpy.python.RevertableDict()
                else:
                    # Ergebnis einer partiellen Bindung.
                    continue
                mapp[name] = val

    def with_pos_only_as_pos_or_kw(self):
        """
        Gibt eine neue `Signature` zurück, bei der `POSITIONAL_ONLY`-Parameter
        in `POSITIONAL_OR_KEYWORD` umgewandelt sind.
        """
        new_params = []
        itparams = iter(self.parameters.values())
        for param in itparams:
            if param.kind == Parameter.POSITIONAL_ONLY:
                new_params.append(param.replace(kind=Parameter.POSITIONAL_OR_KEYWORD))
            else:
                new_params.append(param)
                new_params.extend(itparams)
                break
        return Signature(new_params)

    def apply(self, args, kwargs, ignore_errors=False, partial=False, apply_defaults=True):
        """
        Bindet `args` und `kwargs` und liefert ein Dict für den inneren Scope
        des Aufrufs.

        Verbesserungen gegenüber `inspect.Signature._bind`:
        - Unterstützt `_ignore_extra_kwargs` am Ende der Methode.
        - Verzichtet auf ein `BoundArguments`-Objekt und gibt direkt das Scope-Dict zurück.
        - Unterstützt `ignore_errors`.
        - Wendet Standardwerte automatisch (und lazy) an.
        """

        if not renpy.config.developer:
            ignore_errors = True

        kwargs = dict(kwargs)

        def _raise(exct, msg, *argz, **kwargz):
            if not ignore_errors:
                raise exct(msg.format(*argz, **kwargz)) from None

        # Bindelogik weitgehend aus inspect.Signature._bind übernommen.
        arguments = {}

        parameters = iter(self.parameters.values())
        parameters_ex = ()
        arg_vals = iter(args)

        while True:
            # Positionsargumente gegen die Parameter abgleichen.
            try:
                arg_val = next(arg_vals)
            except StopIteration:
                # Keine Positionsargumente mehr.
                try:
                    param = next(parameters)
                except StopIteration:
                    # Keine Parameter mehr; Rest-kwargs wird nach der Schleife geprüft.
                    break
                else:
                    if param.kind == param.VAR_POSITIONAL:
                        # Leeres *args ist OK; weiter mit kwargs.
                        break
                    elif param.name in kwargs:
                        if param.kind == param.POSITIONAL_ONLY:
                            _raise(
                                TypeError,
                                "{arg!r} parameter is positional only, but was passed as a keyword",
                                arg=param.name,
                            )
                        parameters_ex = (param,)
                        break
                    elif param.kind == param.VAR_KEYWORD or param.default is not param.empty:
                        # Standardwert oder **kwargs vorhanden; mit kwargs fortfahren.
                        parameters_ex = (param,)
                        break
                    else:
                        # Kein Default, kein *args/**kwargs, nicht in kwargs.
                        if partial or ignore_errors:
                            parameters_ex = (param,)
                            break
                        else:
                            if param.kind == param.KEYWORD_ONLY:
                                argtype = " keyword-only"
                            else:
                                argtype = ""
                            msg = "missing a required{argtype} argument: {arg!r}"
                            msg = msg.format(arg=param.name, argtype=argtype)
                            raise TypeError(msg) from None
            else:
                # Positionsargument verarbeiten.
                try:
                    param = next(parameters)
                except StopIteration:
                    _raise(TypeError, "too many positional arguments")
                    break
                else:
                    if param.kind in (param.VAR_KEYWORD, param.KEYWORD_ONLY):
                        _raise(TypeError, "too many positional arguments")
                        break

                    if param.kind == param.VAR_POSITIONAL:
                        # Restliche Positionsargumente in *args sammeln.
                        values = [arg_val]
                        values.extend(arg_vals)
                        arguments[param.name] = tuple(values)
                        break

                    if param.name in kwargs and param.kind != param.POSITIONAL_ONLY:
                        _raise(TypeError, "multiple values for argument {arg!r}", arg=param.name)
                        break

                    arguments[param.name] = arg_val

        # Verbleibende Parameter über Keyword-Argumente auflösen.
        kwargs_param = None
        for param in _chain(parameters_ex, parameters):
            if param.kind == param.VAR_KEYWORD:
                kwargs_param = param
                continue

            if param.kind == param.VAR_POSITIONAL:
                # *args wird nicht über benannte Argumente befüllt.
                continue

            param_name = param.name
            try:
                arg_val = kwargs.pop(param_name)
            except KeyError:
                if (
                    not (partial or ignore_errors)
                    and param.kind != param.VAR_POSITIONAL
                    and param.default is param.empty
                ):
                    raise TypeError("missing a required argument: {arg!r}".format(arg=param_name)) from None

            else:
                if param.kind == param.POSITIONAL_ONLY:
                    # Sicherheitsnetz für fehlerhaft konstruierte Signaturen.
                    _raise(
                        TypeError, "{arg!r} parameter is positional only, but was passed as a keyword", arg=param.name
                    )
                    continue

                arguments[param_name] = arg_val

        if kwargs:
            if kwargs_param is not None:
                arguments[kwargs_param.name] = kwargs
            elif not (ignore_errors or kwargs.pop("_ignore_extra_kwargs", False)):
                raise TypeError("got an unexpected keyword argument {arg!r}".format(arg=next(iter(kwargs))))

        if apply_defaults:
            self.apply_defaults(arguments)
        return arguments

    def __eq__(self, other):
        if self is other:
            return True
        if not isinstance(other, Signature):
            return False

        return tuple(self.parameters.values()) == tuple(other.parameters.values())

    def __str__(self):
        result = []
        render_pos_only_separator = False
        render_kw_only_separator = True
        for param in self.parameters.values():
            formatted = str(param)

            kind = param.kind

            if kind == Parameter.POSITIONAL_ONLY:
                render_pos_only_separator = True
            elif render_pos_only_separator:
                result.append("/")
                render_pos_only_separator = False

            if kind == Parameter.VAR_POSITIONAL:
                render_kw_only_separator = False
            elif kind == Parameter.KEYWORD_ONLY and render_kw_only_separator:
                result.append("*")
                render_kw_only_separator = False

            result.append(formatted)

        if render_pos_only_separator:
            result.append("/")

        return "({})".format(", ".join(result))

    def __repr__(self):
        return "<Signature {}>".format(self)


ParameterInfo = Signature


def apply_arguments(parameters, args, kwargs, ignore_errors=False):
    if not renpy.config.developer:
        ignore_errors = True

    if parameters is None:
        if (args or kwargs) and not ignore_errors:
            raise Exception("Arguments supplied, but parameter list not present")
        else:
            return {}

    return parameters.apply(args or (), kwargs or {}, ignore_errors)


class ArgumentInfo(renpy.object.Object):
    __version__ = 1
    starred_indexes = frozenset()
    doublestarred_indexes = frozenset()

    def after_upgrade(self, version):
        if version < 1:
            arguments = self.arguments
            extrapos = self.extrapos  # type: ignore
            extrakw = self.extrakw  # type: ignore
            length = len(arguments) + bool(extrapos) + bool(extrakw)
            if extrapos:
                self.starred_indexes = {length - 1 - bool(extrakw)}
                arguments.append((None, extrapos))

            if extrakw:
                self.doublestarred_indexes = {length - 1}
                arguments.append((None, extrakw))

    def __init__(self, arguments, starred_indexes=None, doublestarred_indexes=None):
        # Liste von (keyword, expression)-Paaren; keyword=None steht für Positionsargument.
        self.arguments = arguments

        # Indizes für *-Entpackung.
        if starred_indexes is not None:
            self.starred_indexes = starred_indexes

        # Indizes für **-Entpackung.
        if doublestarred_indexes is not None:
            self.doublestarred_indexes = doublestarred_indexes

    def evaluate(self, scope=None):
        """
        Wertet die Argumente aus und gibt `(args_tuple, kwargs_dict)` zurück.
        """

        args = []
        kwargs = renpy.revertable.RevertableDict()

        for i, (k, v) in enumerate(self.arguments):
            value = renpy.python.py_eval(v, locals=scope)

            if i in self.starred_indexes:
                args.extend(value)

            elif i in self.doublestarred_indexes:
                kwargs.update(value)

            elif k is not None:
                kwargs[k] = value
            else:
                args.append(value)

        return tuple(args), kwargs

    def get_code(self):
        l = []

        for i, (keyword, expression) in enumerate(self.arguments):
            if i in self.starred_indexes:
                l.append("*" + expression)

            elif i in self.doublestarred_indexes:
                l.append("**" + expression)

            elif keyword is not None:
                l.append("{}={}".format(keyword, expression))
            else:
                l.append(expression)

        return "(" + ", ".join(l) + ")"

    __str__ = get_code

    def __repr__(self):
        return "<ArgumentInfo {}>".format(self)


EMPTY_PARAMETERS = Signature()
EMPTY_ARGUMENTS = ArgumentInfo((), None, None)
