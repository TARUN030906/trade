import time
from typing import Dict, List, Optional, Any
from .models import StrategyDefinition
from .validator import StrategyValidator

class StrategyVersionManager:
    # Simulates an operational persistence layer
    _db: Dict[str, List[StrategyDefinition]] = {}

    @classmethod
    def save_strategy(cls, strategy: StrategyDefinition) -> StrategyDefinition:
        """
        Saves a new strategy or revision. Auto-increments the version string if strategy ID already exists.
        Runs validators and updates timestamps.
        """
        now_ts = time.time()
        
        # Determine validator status
        is_valid, _ = StrategyValidator.validate(strategy)
        strategy.validation_status = "SUCCESS" if is_valid else "FAILED"
        
        if strategy.id not in cls._db:
            strategy.version = "1.0.0"
            strategy.created_at = now_ts
            strategy.updated_at = now_ts
            cls._db[strategy.id] = [strategy]
        else:
            history = cls._db[strategy.id]
            latest = history[-1]
            
            # Simple version increment logic: minor bump
            try:
                parts = latest.version.split(".")
                parts[-1] = str(int(parts[-1]) + 1)
                new_ver = ".".join(parts)
            except:
                new_ver = "1.0.1"
                
            strategy.version = new_ver
            strategy.created_at = latest.created_at
            strategy.updated_at = now_ts
            history.append(strategy)
            
        return strategy

    @classmethod
    def get_strategy(cls, strategy_id: str, version: Optional[str] = None) -> Optional[StrategyDefinition]:
        """
        Fetches a strategy by its ID and optional version identifier.
        Defaults to returning the latest revision.
        """
        history = cls._db.get(strategy_id)
        if not history:
            return None
            
        if not version:
            return history[-1] # latest
            
        for strat in history:
            if strat.version == version:
                return strat
        return None

    @classmethod
    def list_history(cls, strategy_id: str) -> List[StrategyDefinition]:
        """
        Lists all captured revisions of the strategy.
        """
        return cls._db.get(strategy_id, [])

    @classmethod
    def compare_versions(cls, strategy_id: str, version_a: str, version_b: str) -> Dict[str, Any]:
        """
        Compares two versions of a strategy and returns a diff summary.
        """
        strat_a = cls.get_strategy(strategy_id, version_a)
        strat_b = cls.get_strategy(strategy_id, version_b)
        
        if not strat_a or not strat_b:
            return {"error": "One or both versions not found."}
            
        diff = {
            "strategy_id": strategy_id,
            "version_a": version_a,
            "version_b": version_b,
            "parameter_diffs": {},
            "rule_changes": False
        }
        
        # Compare parameters
        all_params = set(strat_a.parameters.keys()).union(strat_b.parameters.keys())
        for k in all_params:
            val_a = strat_a.parameters.get(k)
            val_b = strat_b.parameters.get(k)
            if val_a != val_b:
                diff["parameter_diffs"][k] = {"from": val_a, "to": val_b}
                
        # Compare rule counts
        if (len(strat_a.entry_rules.rules) != len(strat_b.entry_rules.rules) or
            len(strat_a.indicators) != len(strat_b.indicators)):
            diff["rule_changes"] = True
            
        return diff
        
    @classmethod
    def list_all_strategies(cls) -> List[StrategyDefinition]:
        """
        Lists the latest version of all registered strategies.
        """
        return [history[-1] for history in cls._db.values() if history]
