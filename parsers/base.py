
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later


from abc import ABC, abstractmethod

class Base_Parser(ABC):

    selection = "types"
    category = None

    @abstractmethod
    def parse(self, element, registry):
        raise NotImplementedError