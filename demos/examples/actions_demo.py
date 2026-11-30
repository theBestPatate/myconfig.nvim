import sys
import os
from collections import OrderedDict

def describe(rows):
    items = OrderedDict()
    for row in rows:
        items[row] = items.get(row, 0) + 1
    return items
