"""
MCP Client for Remote System Integration
Provides interface to mini-sparx MCP Remote Access Server
"""

import requests
from typing import Dict, Any, Optional, List
import logging


class MCPClient:
    """Client for interacting with mini-sparx MCP Remote Access Server"""

    def __init__(self, server_url: str, api_key: str):
        """
        Initialize MCP Client

        Args:
            server_url: Base URL of MCP server (e.g., http://192.168.1.12:8888)
            api_key: API key for authentication
        """
        self.server_url = server_url.rstrip('/')
        self.api_key = api_key
        self.headers = {"Authorization": f"Bearer {api_key}"}
        self.logger = logging.getLogger(__name__)

    def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        Make HTTP request to MCP server

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint
            **kwargs: Additional request parameters

        Returns:
            Response JSON data
        """
        url = f"{self.server_url}{endpoint}"
        kwargs.setdefault('headers', {}).update(self.headers)

        try:
            response = requests.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"MCP request failed: {e}")
            raise

    def health_check(self) -> Dict[str, Any]:
        """Check MCP server health"""
        return self._request("GET", "/api/health-check")

    def get_system_status(self) -> Dict[str, Any]:
        """Get mini-sparx system status"""
        return self._request("GET", "/api/system/status")

    def list_docker_containers(self) -> List[Dict[str, Any]]:
        """List all Docker containers on mini-sparx"""
        response = self._request("GET", "/api/docker/containers")
        return response.get("containers", [])

    def execute_command(self, command: str, timeout: int = 30) -> Dict[str, Any]:
        """
        Execute shell command on mini-sparx

        Args:
            command: Shell command to execute
            timeout: Command timeout in seconds

        Returns:
            Command execution result
        """
        payload = {
            "command": command,
            "timeout": timeout
        }
        return self._request("POST", "/api/execute", json=payload)

    def read_file(self, path: str) -> str:
        """
        Read file from mini-sparx

        Args:
            path: File path on mini-sparx

        Returns:
            File contents
        """
        payload = {"path": path}
        response = self._request("POST", "/api/files/read", json=payload)
        return response.get("content", "")

    def write_file(self, path: str, content: str) -> Dict[str, Any]:
        """
        Write file to mini-sparx

        Args:
            path: File path on mini-sparx
            content: File content to write

        Returns:
            Write operation result
        """
        payload = {
            "path": path,
            "content": content
        }
        return self._request("POST", "/api/files/write", json=payload)

    def docker_start(self, container_id: str) -> Dict[str, Any]:
        """Start Docker container"""
        return self._request("POST", f"/api/docker/containers/{container_id}/start")

    def docker_stop(self, container_id: str) -> Dict[str, Any]:
        """Stop Docker container"""
        return self._request("POST", f"/api/docker/containers/{container_id}/stop")

    def docker_restart(self, container_id: str) -> Dict[str, Any]:
        """Restart Docker container"""
        return self._request("POST", f"/api/docker/containers/{container_id}/restart")

    def docker_logs(self, container_id: str, tail: int = 100) -> str:
        """Get Docker container logs"""
        response = self._request(
            "GET",
            f"/api/docker/containers/{container_id}/logs",
            params={"tail": tail}
        )
        return response.get("logs", "")

    def is_available(self) -> bool:
        """Check if MCP server is available"""
        try:
            self.health_check()
            return True
        except Exception:
            return False

    def __repr__(self):
        return f"MCPClient(server_url={self.server_url})"
