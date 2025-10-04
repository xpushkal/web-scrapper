"""
WebScraper - A general-purpose web scraping toolkit.

This package provides intelligent web scraping capabilities with automatic
content detection, smart field extraction, and support for both static and
dynamic (JavaScript-rendered) pages.
"""

__version__ = "1.0.0"
__author__ = "WebScraper Contributors"

from .core import GenericScraper, Record

__all__ = ['GenericScraper', 'Record']
