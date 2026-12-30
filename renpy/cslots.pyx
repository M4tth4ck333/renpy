# cython: language_level=3
# Copyright 2004-2026 Tom Rothamel <pytom@bishoujo.us>
#
# Permission is hereby granted, free of charge, to any person
# obtaining a copy of this software and associated documentation files
# (the "Software"), to deal in the Software without restriction,
# including without limitation the rights to use, copy, modify, merge,
# publish, distribute, sublicense, and/or sell copies of the Software,
# and to permit persons to whom the Software is furnished to do so,
# subject to following conditions:
#
# The above copyright notice and this permission notice shall be
# included in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
# LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
# WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

"""
Cslots (.pyx) mit CFFI-kompatibler Buffer-Bruecke, typisierter Cast-Iteration
und IPython/Jupyter-Rendering.
"""

from cpython.mem cimport PyMem_Calloc, PyMem_Free
from cpython.object cimport PyObject, PyTypeObject, Py_TPFLAGS_HAVE_GC, PyObject_Free
from cpython.ref cimport Py_XINCREF, Py_XDECREF
from libc.stdint cimport uint8_t, uint16_t, uint32_t, uint64_t

from copyreg import __newobj__
import html
import sys
import typing

cdef unsigned char COMPRESSED_FLAG = 0x80
cdef unsigned char INDEX_COUNT_MASK = 0x7F
cdef unsigned char INTEGER_FLAG = 0x01
cdef unsigned char DEFAULT_VALUE = 0xFF

cdef unsigned char CFFI_TAG_DEFAULT = 0x00
cdef unsigned char CFFI_TAG_INT = 0x01
cdef unsigned char CFFI_TAG_OBJECT = 0x02

cdef union Value:
    PyObject *object
    unsigned long long integer

cdef struct CFFISlotView:
    uint8_t index_count
    uint8_t value_count
    uint16_t col_offset
    uint32_t linenumber
    uint64_t *values
    uint8_t *indexes


cdef class CMetaclass(type):

    cdef public unsigned char _cslot_count
    cdef public dict _cslot_setters
    cdef public list _cslot_fields
    cdef public bint _cslot_linenumbers
    cdef public bint _cslot_has_getstate


cdef class CObject:

    cdef unsigned char index_count
    cdef unsigned char value_count
    cdef public unsigned short col_offset
    cdef public unsigned int linenumber
    cdef Value *values

    def __cinit__(self):
        cdef CMetaclass cbase = <CMetaclass> type(self)
        cdef unsigned char i
        cdef unsigned char cslot_count = cbase._cslot_count

        self.value_count = cslot_count
        self.index_count = cslot_count
        self.values = <Value *> PyMem_Calloc(1, cslot_count * sizeof(Value) + cslot_count)

        cdef unsigned char *indexes = <unsigned char *>(self.values + cslot_count)
        for i in range(cslot_count):
            indexes[i] = i

    def __dealloc__(self):
        cdef unsigned char i
        for i in range(self.value_count):
            if not (self.values[i].integer & INTEGER_FLAG):
                Py_XDECREF(self.values[i].object)
        PyMem_Free(self.values)

    def _kill(self):
        cdef unsigned char i
        for i in range(self.value_count):
            if not (self.values[i].integer & INTEGER_FLAG):
                Py_XDECREF(self.values[i].object)
            self.values[i].object = NULL

    def _compress(self):
        if self.index_count & COMPRESSED_FLAG:
            return

        cdef unsigned char *old_indexes = <unsigned char *>(self.values + self.value_count)
        cdef unsigned char new_value_count = 0
        cdef unsigned char new_index_count = 0
        cdef unsigned char i
        cdef unsigned char index

        for i in range(self.index_count):
            index = old_indexes[i]
            if self.values[index].object is NULL:
                continue
            new_value_count += 1
            new_index_count = i + 1

        cdef Value *new_values = <Value *> PyMem_Calloc(1, new_value_count * sizeof(Value) + new_index_count)
        cdef unsigned char *new_indexes = <unsigned char *>(new_values + new_value_count)

        self.value_count = 0
        for i in range(new_index_count):
            index = old_indexes[i]
            if self.values[index].object is NULL:
                new_indexes[i] = DEFAULT_VALUE
                continue
            new_values[self.value_count] = self.values[index]
            new_indexes[i] = self.value_count
            self.value_count += 1

        self.index_count = new_index_count | COMPRESSED_FLAG
        PyMem_Free(self.values)
        self.values = new_values

    def _decompress(self):
        cdef unsigned char i
        cdef unsigned char index

        if not (self.index_count & COMPRESSED_FLAG):
            return

        cdef CMetaclass cbase = <CMetaclass> type(self)
        cdef unsigned char cslot_count = cbase._cslot_count
        cdef unsigned char *old_indexes = <unsigned char *>(self.values + self.value_count)

        cdef Value *new_values = <Value *> PyMem_Calloc(1, cslot_count * sizeof(Value) + cslot_count)
        cdef unsigned char *new_indexes = <unsigned char *>(new_values + cslot_count)

        for i in range(cslot_count):
            new_indexes[i] = i

        for i in range(self.index_count & INDEX_COUNT_MASK):
            index = old_indexes[i]
            if index >= self.value_count:
                continue
            new_values[i] = self.values[index]

        PyMem_Free(self.values)
        self.values = new_values
        self.index_count = cslot_count
        self.value_count = cslot_count

    def __sizeof__(self):
        return sizeof(CObject) + self.value_count * sizeof(Value) + (self.index_count & INDEX_COUNT_MASK)

    cdef CFFISlotView _ffi_view(self):
        cdef CFFISlotView view
        view.index_count = self.index_count
        view.value_count = self.value_count
        view.col_offset = self.col_offset
        view.linenumber = self.linenumber
        view.values = <uint64_t *> self.values
        view.indexes = <uint8_t *> (self.values + self.value_count)
        return view

    def cffi_view_ptr(self) -> int:
        """Liefert die Adresse einer kurzlebigen CFFISlotView-Kopie fuer ffi.cast('CFFISlotView *', addr)."""
        cdef CFFISlotView *view = <CFFISlotView *> PyMem_Calloc(1, sizeof(CFFISlotView))
        if view is NULL:
            raise MemoryError("PyMem_Calloc failed for CFFISlotView")
        view[0] = self._ffi_view()
        return <uintptr_t> view

    def iter_typed_slots(self):
        """Typisierte Iteration ueber die Slot-Indizes und Value-Tags via C-Cast."""
        cdef CMetaclass ctype = <CMetaclass> type(self)
        cdef list fields = ctype._cslot_fields
        cdef unsigned char n = self.index_count & INDEX_COUNT_MASK
        cdef unsigned char *indexes = <unsigned char *>(self.values + self.value_count)
        cdef Value *vals = <Value *> self.values
        cdef unsigned char i, idx
        cdef Value v
        cdef str name
        cdef list out = []

        for i in range(n):
            name = fields[i] if i < len(fields) else f"slot_{i}"
            idx = indexes[i]
            if idx == DEFAULT_VALUE or idx >= self.value_count:
                out.append((name, CFFI_TAG_DEFAULT, None))
                continue

            v = vals[idx]
            if v.integer & INTEGER_FLAG:
                out.append((name, CFFI_TAG_INT, <long long>(v.integer >> 1)))
            elif v.object is not NULL:
                out.append((name, CFFI_TAG_OBJECT, <object> v.object))
            else:
                out.append((name, CFFI_TAG_DEFAULT, None))

        return iter(out)

    def _repr_html_(self) -> str:
        """IPython/Jupyter-Rendering der Slots inklusive Tag-Typ und Kompressionsstatus."""
        cdef str cls_name = html.escape(type(self).__name__)
        cdef bint comp = bool(self.index_count & COMPRESSED_FLAG)
        cdef list rows = []
        cdef str name, tag_label
        cdef unsigned char tag
        cdef object val

        for name, tag, val in self.iter_typed_slots():
            if tag == CFFI_TAG_INT:
                tag_label = "int"
            elif tag == CFFI_TAG_OBJECT:
                tag_label = "obj"
            else:
                tag_label = "default"
            rows.append(
                f"<tr><td><code>{html.escape(name)}</code></td>"
                f"<td><code>{tag_label}</code></td>"
                f"<td><code>{html.escape(repr(val))}</code></td></tr>"
            )

        body = (
            f"<table><thead><tr><th>Slot</th><th>Tag</th><th>Wert</th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table>"
            if rows
            else "<em>keine Slots</em>"
        )
        return (
            f"<div style='font-family:monospace;border:1px solid #666;padding:8px;border-radius:4px;'>"
            f"<b>{cls_name}</b> [{html.escape(sys.implementation.name)}] "
            f"L{self.linenumber}:C{self.col_offset} | compressed={comp} | "
            f"values={self.value_count} | slots={self.index_count & INDEX_COUNT_MASK}"
            f"<div style='margin-top:6px;'>{body}</div></div>"
        )

    def __reduce_ex__(self, protocol):
        cdef CMetaclass ctype = <CMetaclass> type(self)
        cdef dict slots
        cdef list cslot_fields
        cdef unsigned char *indexes
        cdef unsigned char i, index
        cdef Value v

        if ctype._cslot_has_getstate:
            state = self.__getstate__()
        else:
            if ctype._cslot_linenumbers:
                slots = {"linenumber": self.linenumber, "col_offset": self.col_offset}
            else:
                slots = {}

            cslot_fields = ctype._cslot_fields
            indexes = <unsigned char *>(self.values + self.value_count)

            for i in range(self.index_count & INDEX_COUNT_MASK):
                if indexes[i] == DEFAULT_VALUE:
                    continue
                index = indexes[i]
                if index >= self.value_count:
                    continue
                v = self.values[index]
                if v.integer & INTEGER_FLAG:
                    slots[cslot_fields[i]] = v.integer >> 1
                elif v.object is not NULL:
                    slots[cslot_fields[i]] = <object> v.object

            state = (None, slots)

        return (__newobj__, (type(self),), state)

    def __setstate__(self, state):
        cdef CMetaclass ctype = <CMetaclass> type(self)
        cdef dict cslot_setters = ctype._cslot_setters
        cdef dict d
        name = None

        if type(state) is tuple:
            for d in (<tuple> state):
                if d is None:
                    continue
                for k, v in d.items():
                    f = cslot_setters.get(k, None)
                    if f is not None:
                        f(self, v)
                    elif k == "name":
                        name = v
        elif type(state) is dict:
            d = state
            for k, v in d.items():
                f = cslot_setters.get(k, None)
                if f is not None:
                    f(self, v)
                elif k == "name":
                    name = v
        else:
            raise TypeError("Invalid state type.")

        if name:
            try:
                setattr(self, "name", name)
            except AttributeError:
                pass


cdef class Slot:

    cdef public int number
    cdef public object default_value
    cdef public str name

    def __class_getitem__(self, arg):
        return None

    def __init__(self, default_value=None):
        self.default_value = default_value

    def __get__(self, CObject instance, owner):
        if instance is None:
            return self

        if self.number >= (instance.index_count & INDEX_COUNT_MASK):
            return self.default_value

        cdef unsigned char *indexes = <unsigned char *>(instance.values + instance.value_count)
        cdef int index = indexes[self.number]

        if index >= instance.value_count:
            return self.default_value

        if instance.values[index].integer & INTEGER_FLAG:
            return instance.values[index].integer >> 1

        cdef PyObject *rv = instance.values[index].object
        if rv is NULL:
            return self.default_value

        return <object> rv

    def __set__(self, CObject instance, value):
        cdef PyObject *v

        if instance is None:
            raise AttributeError("Slot is not bound to an instance.")

        if (type(value) is type(self.default_value)) and (value == self.default_value):
            v = NULL
        else:
            v = <PyObject *> value

        if instance.index_count & COMPRESSED_FLAG:
            instance._decompress()

        if self.number >= (instance.index_count & INDEX_COUNT_MASK):
            raise AttributeError("Slot number is too large for object.")

        cdef unsigned char *indexes = <unsigned char *>(instance.values + instance.value_count)
        cdef int index = indexes[self.number]

        if index >= instance.value_count:
            raise AttributeError("Index is too large for object.")

        if not (instance.values[index].integer & INTEGER_FLAG):
            Py_XDECREF(instance.values[index].object)

        Py_XINCREF(v)
        instance.values[index].object = v


cdef class IntegerSlot(Slot):

    cdef long long default_int_value

    def __init__(self, default_value=0):
        super(IntegerSlot, self).__init__(default_value)
        self.default_int_value = default_value

    def __set__(self, CObject instance, unsigned int value):
        cdef Value v

        if value == self.default_int_value:
            v.object = NULL
        else:
            v.integer = (<unsigned long long> value << 1) | INTEGER_FLAG

        if instance.index_count & COMPRESSED_FLAG:
            instance._decompress()

        if self.number >= (instance.index_count & INDEX_COUNT_MASK):
            raise AttributeError("Slot number is too large for object.")

        cdef unsigned char *indexes = <unsigned char *>(instance.values + instance.value_count)
        cdef int index = indexes[self.number]

        if index >= instance.value_count:
            raise AttributeError("Index is too large for object.")

        if not (instance.values[index].integer & INTEGER_FLAG):
            Py_XDECREF(instance.values[index].object)

        instance.values[index] = v


class Metaclass(CMetaclass):

    def __new__(cls, name, bases, namespace, **kwds):
        if len(bases) != 1:
            raise TypeError("cslots.Object only supports single inheritance.")

        namespace["__slots__"] = []
        base = bases[0]

        cdef CMetaclass cbase

        if base is CObject:
            cslot_count = 0
            cslot_setters = {"linenumber": CObject.linenumber.__set__, "col_offset": CObject.col_offset.__set__}
            cslot_fields = []
            cslot_linenumbers = False
            cslot_has_getstate = False
        else:
            cbase = <CMetaclass> base
            cslot_count = cbase._cslot_count
            cslot_setters = dict(cbase._cslot_setters)
            cslot_fields = list(cbase._cslot_fields)
            cslot_linenumbers = cbase._cslot_linenumbers
            cslot_has_getstate = cbase._cslot_has_getstate

        rv = CMetaclass.__new__(cls, name, bases, namespace, **kwds)
        annotations = rv.__annotations__

        for k, v in annotations.items():
            if typing.get_origin(v) is typing.ClassVar:
                continue

            if v is int:
                default_value = namespace.get(k, 0)
                namespace[k] = IntegerSlot(default_value)
            else:
                default_value = namespace.get(k, None)
                namespace[k] = Slot(default_value)

            setattr(rv, k, namespace[k])

        for k, v in namespace.items():
            if isinstance(v, Slot):
                v.number = cslot_count
                v.name = k
                cslot_fields.append(k)
                cslot_setters[k] = v.__set__
                cslot_count += 1

        cdef CMetaclass crv = <CMetaclass> rv
        crv._cslot_count = cslot_count
        crv._cslot_setters = cslot_setters
        crv._cslot_fields = cslot_fields
        crv._cslot_linenumbers = namespace.get("_cslot_linenumbers", cslot_linenumbers)
        crv._cslot_has_getstate = cslot_has_getstate or ("__getstate__" in namespace)

        cdef PyTypeObject *pto = <PyTypeObject *> rv
        pto.tp_flags = pto.tp_flags & ~(Py_TPFLAGS_HAVE_GC)
        pto.tp_traverse = NULL
        pto.tp_clear = NULL
        pto.tp_dealloc = <void (*)(PyObject *) noexcept> PyObject_Free

        return rv


class Object(CObject, metaclass=Metaclass):
    pass
