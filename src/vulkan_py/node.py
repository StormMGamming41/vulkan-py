
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later


class Node:
    _parent = None          # class-level defaults: keep __getattr__ on Instance/Device out of this
    _children = ()
    _open = False

    def _init_node(self, parent=None):
        self._parent, self._children, self._open = parent, [], True
        if parent is not None:
            parent._children.append(self)

    def _destroy_self(self):
        raise NotImplementedError

    def close(self):
        if not self._open:                      # idempotent
            return
        self._open = False
        errors = []
        for child in reversed(list(self._children)):    # newest first
            try:
                child.close()
            except Exception as e:
                errors.append(e)                        # keep going: destroy the rest
        self._children = []
        try:
            self._destroy_self()
        except Exception as e:
            errors.append(e)
        p = self._parent
        if p is not None:
            p._children = [c for c in p._children if c is not self]
        if errors:
            raise errors[0]

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

