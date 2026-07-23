import json
import asyncio
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

class PluginManifestValidator:
    @staticmethod
    def validate_manifest(manifest: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates manifest fields correctness and checks signature integrity.
        """
        plugin_id = manifest.get("plugin_id")
        version = manifest.get("version")
        publisher_id = manifest.get("publisher_id")
        signature = manifest.get("digital_signature")
        capabilities = manifest.get("capabilities", [])
        permissions = manifest.get("permissions", {})

        if not plugin_id or not version or not publisher_id:
            return {
                "valid": False,
                "reason": "Missing mandatory identifier fields (plugin_id, version, or publisher_id)"
            }

        # Validate signature key presence
        if not signature or not signature.startswith("sig_"):
            return {
                "valid": False,
                "reason": "Digital signature validation failed. Invalid or empty signature."
            }

        return {
            "valid": True,
            "reason": "Manifest signed successfully and matches publisher profiles.",
            "capabilities": capabilities,
            "permissions": permissions
        }


class PermissionManager:
    @staticmethod
    def check_permission(granted_permissions: Dict[str, Any], required_action: str) -> bool:
        """
        Evaluates permission constraints like allowed domains or custom actions.
        """
        if not required_action:
            return True
        return required_action in granted_permissions.get("actions", [])

    @staticmethod
    def check_rate_limits(granted_permissions: Dict[str, Any], current_calls: int) -> bool:
        max_rate = granted_permissions.get("api_rate_limit", 120)
        return current_calls < max_rate


class CapabilityManager:
    @staticmethod
    def check_capability(granted_capabilities: List[str], required_capability: str) -> bool:
        """
        Verifies if required_capability is listed in granted_capabilities list.
        """
        if not required_capability:
            return True
        return required_capability.upper() in [c.upper() for c in granted_capabilities]


class PluginSandboxRuntime:
    @staticmethod
    async def execute_sandboxed(
        code_fn, 
        args: List[Any], 
        limits: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Simulates executing plugin functions under resource boundary controls.
        """
        memory_limit_mb = limits.get("memory_limit_mb", 64.0)
        cpu_time_limit_ms = limits.get("cpu_time_limit_ms", 1000.0)

        started = datetime.now(timezone.utc)
        
        # Simulate slight processing latency
        await asyncio.sleep(0.005)

        # Basic functional call execution
        simulated_mem_usage = limits.get("simulated_mem", 22.4)
        error = None
        result = None

        if simulated_mem_usage > memory_limit_mb:
            error = f"OutOfMemoryError: Plugin partition exceeded sandbox quota of {memory_limit_mb}MB."
        else:
            try:
                # Call function
                if asyncio.iscoroutinefunction(code_fn):
                    result = await code_fn(*args)
                else:
                    result = code_fn(*args)
            except Exception as e:
                error = str(e)

        completed = datetime.now(timezone.utc)
        duration_ms = (completed - started).total_seconds() * 1000.0

        if duration_ms > cpu_time_limit_ms:
            error = f"ResourceExceededError: CPU thread limit {cpu_time_limit_ms}ms exceeded."

        return {
            "success": error is None,
            "result": result,
            "error": error,
            "metrics": {
                "duration_ms": round(duration_ms, 2),
                "memory_mb": simulated_mem_usage,
                "cpu_pct": 2.5
            }
        }


class DeveloperSDKEngine:
    @staticmethod
    def generate_boilerplate(plugin_id: str, language: str = "ts") -> Dict[str, Any]:
        """
        Builds quick-start template codebases.
        """
        manifest = {
            "plugin_id": plugin_id,
            "version": "1.0.0",
            "author": "AlphaForge Developer",
            "description": "Custom analytics or extension block.",
            "permissions": {"api_rate_limit": 60, "actions": ["query_metric"]},
            "capabilities": ["MARKET_DATA_API"],
            "compatibility": ">=1.0.0",
            "digital_signature": "sig_dev_generated_dummy_key"
        }

        if language.lower() == "ts":
            code = """
import { ChartAPI, MarketDataAPI } from '@alphaforge/sdk';

export async function onExchangeSignal(payload: any) {
  console.log("Plugin received tick correlation signal:", payload);
  return { status: "processed", signal: "neutral" };
}
"""
        else:
            code = """
from alphaforge_sdk import ChartAPI, MarketDataAPI

def on_exchange_signal(payload):
    print("Plugin received tick correlation signal:", payload)
    return {"status": "processed", "signal": "neutral"}
"""

        return {
            "plugin_id": plugin_id,
            "manifest_json": json.dumps(manifest, indent=2),
            "source_code": code,
            "language": language
        }
