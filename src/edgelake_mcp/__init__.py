"""
EdgeLake MCP Server

A Model Context Protocol server for EdgeLake distributed database.

License: Mozilla Public License 2.0
"""

__version__ = "1.0.7"
__author__ = "EdgeLake"
__license__ = "MPL-2.0"

from .server import EdgeLakeMCPServer
from .client import EdgeLakeClient
from .query import QueryBuilder
from .config import Config

__all__ = [
    "EdgeLakeMCPServer",
    "EdgeLakeClient",
    "QueryBuilder",
    "Config",
]
