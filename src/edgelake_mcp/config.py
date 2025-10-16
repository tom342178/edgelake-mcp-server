"""
Configuration Management for EdgeLake MCP Server

Loads configuration from environment variables with sensible defaults.
Supports multiple node configurations for flexible node selection.

License: Mozilla Public License 2.0
"""

import os
import logging
from typing import Optional, List, Dict

logger = logging.getLogger('edgelake-mcp-server.config')


class NodeConfig:
    """Configuration for a single EdgeLake node"""

    def __init__(self, name: str, host: str, port: int, is_default: bool = False):
        """
        Initialize node configuration.

        Args:
            name: Human-readable name for the node (e.g., "production", "dev")
            host: EdgeLake node IP/hostname
            port: EdgeLake REST API port
            is_default: Whether this is the default node
        """
        self.name = name
        self.host = host
        self.port = port
        self.is_default = is_default

    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            "name": self.name,
            "host": self.host,
            "port": self.port,
            "is_default": self.is_default
        }

    def __repr__(self) -> str:
        default_str = " (default)" if self.is_default else ""
        return f"NodeConfig(name={self.name}, host={self.host}, port={self.port}{default_str})"


class Config:
    """Server configuration loaded from environment variables"""

    def __init__(
        self,
        edgelake_host: str = "127.0.0.1",
        edgelake_port: int = 32049,
        request_timeout: int = 20,
        max_workers: int = 10,
        log_level: str = "INFO",
        nodes: Optional[List[NodeConfig]] = None
    ):
        """
        Initialize configuration.

        Args:
            edgelake_host: Default EdgeLake node IP/hostname
            edgelake_port: Default EdgeLake REST API port
            request_timeout: HTTP request timeout in seconds
            max_workers: Maximum concurrent worker threads
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
            nodes: List of configured EdgeLake nodes
        """
        self.edgelake_host = edgelake_host
        self.edgelake_port = edgelake_port
        self.request_timeout = request_timeout
        self.max_workers = max_workers
        self.log_level = log_level
        self.nodes = nodes or []

    @classmethod
    def from_env(cls) -> 'Config':
        """
        Load configuration from environment variables.

        Environment Variables:
            EDGELAKE_HOST: EdgeLake node IP/hostname (default: 127.0.0.1)
            EDGELAKE_PORT: EdgeLake REST API port (default: 32049)
            EDGELAKE_TIMEOUT: Request timeout in seconds (default: 20)
            EDGELAKE_MAX_WORKERS: Max concurrent threads (default: 10)
            LOG_LEVEL: Logging level (default: INFO)
            EDGELAKE_NODES: Additional nodes in format "name:host:port,name:host:port"
                           Example: "dev:192.168.1.107:32349,staging:192.168.1.108:32349"

        Returns:
            Config instance
        """
        edgelake_host = os.getenv("EDGELAKE_HOST", "127.0.0.1")
        edgelake_port = int(os.getenv("EDGELAKE_PORT", "32049"))
        request_timeout = int(os.getenv("EDGELAKE_TIMEOUT", "20"))
        max_workers = int(os.getenv("EDGELAKE_MAX_WORKERS", "10"))
        log_level = os.getenv("LOG_LEVEL", "INFO").upper()

        # Build list of nodes
        nodes = []

        # Add default node (from EDGELAKE_HOST/PORT)
        default_node = NodeConfig(
            name="default",
            host=edgelake_host,
            port=edgelake_port,
            is_default=True
        )
        nodes.append(default_node)

        # Parse additional nodes from EDGELAKE_NODES env var
        nodes_env = os.getenv("EDGELAKE_NODES", "")
        if nodes_env.strip():
            for node_str in nodes_env.split(","):
                node_str = node_str.strip()
                if not node_str:
                    continue
                try:
                    parts = node_str.split(":")
                    if len(parts) != 3:
                        logger.warning(f"Invalid node format: {node_str} (expected name:host:port)")
                        continue

                    name, host, port = parts
                    node = NodeConfig(
                        name=name.strip(),
                        host=host.strip(),
                        port=int(port.strip()),
                        is_default=False
                    )
                    nodes.append(node)
                    logger.info(f"Added alternate node: {node}")
                except Exception as e:
                    logger.warning(f"Failed to parse node '{node_str}': {e}")

        config = cls(
            edgelake_host=edgelake_host,
            edgelake_port=edgelake_port,
            request_timeout=request_timeout,
            max_workers=max_workers,
            log_level=log_level,
            nodes=nodes
        )

        logger.info(f"Configuration loaded: {len(nodes)} node(s), default={config.edgelake_host}:{config.edgelake_port}")
        return config

    def get_node(self, name: str) -> Optional[NodeConfig]:
        """
        Get node configuration by name.

        Args:
            name: Node name to look up

        Returns:
            NodeConfig if found, None otherwise
        """
        for node in self.nodes:
            if node.name == name:
                return node
        return None

    def get_default_node(self) -> Optional[NodeConfig]:
        """
        Get the default node configuration.

        Returns:
            NodeConfig marked as default, or None if not found
        """
        for node in self.nodes:
            if node.is_default:
                return node
        return None

    def __repr__(self) -> str:
        return (
            f"Config(host={self.edgelake_host}, port={self.edgelake_port}, "
            f"timeout={self.request_timeout}, workers={self.max_workers}, "
            f"log_level={self.log_level}, nodes={len(self.nodes)})"
        )