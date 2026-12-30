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


# Pickling für NoneType erlauben.
import builtins
import functools
import inspect
from collections.abc import Callable
from typing import Any

builtins.NoneType = type(None)  # type: ignore


class Object:
    """
    Eigene Basisklasse mit Methoden zur Vereinfachung der Serialisierung.
    """

    __version__ = 0
    """
    Version des Typs. Das Setzen auf einer Instanz wird stillschweigend ignoriert.
    Wird verwendet, wenn ein Typ so geändert wurde, dass beim Unpickling zusätzliche
    Arbeit nötig ist. Für reine neue Felder reicht meist ein Klassenattribut mit
    sinnvollem Standardwert.
    """

    nosave = []
    """
    Liste von Feldnamen, die automatisch aus den Pickle-Daten entfernt werden.
    Verhindert das Speichern nicht pickelbarer, gecachter oder unnötiger Daten.

    Ist ein Klassenattribut; das Setzen auf einer Instanz wird stillschweigend
    ignoriert.
    """

    def __getstate__(self):
        rv = self.__dict__.copy()

        for f in self.nosave:
            rv.pop(f, None)

        rv["__version__"] = self.__version__

        return rv

    after_setstate = None
    """
    Falls nicht None, eine Methode ohne Argumente, die nach dem Unpickling
    aufgerufen wird.

    Wird meist genutzt, um Werte für `nosave`-Felder zu setzen.
    """

    def after_upgrade(self, version):
        """
        Wird nach dem Unpickling aufgerufen, wenn die Version im Pickle-Objekt
        von der Typversion abweicht. `version` ist die Version des Pickle-Objekts.
        """

        raise NotImplementedError

    def __setstate__(self, new_dict):
        version = new_dict.pop("__version__", 0)

        self.__dict__.update(new_dict)

        if version != self.__version__:
            self.after_upgrade(version)

        if self.after_setstate:
            self.after_setstate()

    def __init_subclass__(cls):
        if getattr(cls, "__slots__", None):
            raise TypeError("Nicht-leere __slots__ werden für Untertypen von 'renpy.object.Object' nicht unterstützt")

        if cls.__version__ and cls.after_upgrade is Object.after_upgrade:
            raise TypeError(f"Klasse {cls.__name__} überschreibt die Methode 'after_upgrade' nicht")

        super().__init_subclass__()


sentinels = {}


class Sentinel:
    """
    Repräsentiert ein Sentinel-Objekt. Zu jedem Zeitpunkt existiert im System
    genau ein Sentinel-Objekt pro Namen.
    """

    def __new__(cls, name):
        rv = sentinels.get(name, None)

        if rv is None:
            rv = object.__new__(cls)
            sentinels[name] = rv

        return rv

    def __init__(self, name):
        self.name = name

    def __reduce__(self):
        return (Sentinel, (self.name,))

    def __repr__(self):
        return f"renpy.object.Sentinel({self.name!r})"


@functools.lru_cache(maxsize=50)
def _takes_keyword(f: Callable[..., Any], name: str) -> bool:
    """
    Gecachte Implementierung von `takes_keyword`. Das Callable muss hashbar sein.
    """

    try:
        parameters = inspect.signature(f).parameters
    except (TypeError, ValueError):
        return False

    parameter = parameters.get(name)

    if parameter is not None and parameter.kind in (
        inspect.Parameter.POSITIONAL_OR_KEYWORD,
        inspect.Parameter.KEYWORD_ONLY,
    ):
        return True

    return any(p.kind is inspect.Parameter.VAR_KEYWORD for p in parameters.values())


def takes_keyword(f: Callable[..., Any], name: str) -> bool:
    """
    Gibt True zurück, wenn `f` mit dem Keyword-Argument `name` aufgerufen werden
    kann (kein reiner Positions-Parameter oder akzeptiert ``**kwargs``).

    Gedacht für optionale Keyword-Argumente an Callables, die älter als die
    Schnittstelle sein können (z. B. Funktionen auf `config`-Variablen). Kann die
    Signatur nicht ermittelt werden (wie bei manchen C-Callables), wird False
    zurückgegeben, sodass nur die älteste Aufrufkonvention greift.

    Ergebnisse werden für die 50 zuletzt genutzten Callables gecacht; `f` sollte
    daher langlebig sein. Nicht hashbare Callables werden unterstützt, aber nicht
    gecacht.
    """

    try:
        return _takes_keyword(f, name)
    except TypeError:
        # f ist nicht hashbar.
        return _takes_keyword.__wrapped__(f, name)
