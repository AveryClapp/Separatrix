"""Reproduce pandas extension registration on each D73R pooled worker."""

from importlib import import_module

import_module("pandas.tests.extension.decimal.array")
