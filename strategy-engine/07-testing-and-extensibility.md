# Strategy Builder & Execution Framework — Testing Strategy

> Pytest DAG circular validators, parameter validation alerts, dynamic rule runs unit tests, and plugin hooks.

---

## 1. Automated Integration & Testing

The cycle validation algorithms, node validations, and logical block evaluations are verified using our pytest suite.

### 1.1 Circular Dependency Verification

```python
import pytest
from src.workflow.validator import DAGValidator

def test_dag_validation_circular_dependencies():
    """
    Given a visual strategy workflow containing a circular link (Node A -> Node B -> Node C -> Node A)
    When evaluated by the DAGValidator
    Then the engine must detect the loop, fail validation, and raise a ValueError.
    """
    validator = DAGValidator()
    
    # Configure circular JSON DAG
    circular_dag_nodes = [
        {"id": "node_a", "type": "INDICATOR_CONDITION"},
        {"id": "node_b", "type": "INDICATOR_CONDITION"},
        {"id": "node_c", "type": "DECISION_BLOCK"}
    ]
    
    circular_dag_edges = [
        {"from": "node_a", "to": "node_b"},
        {"from": "node_b", "to": "node_c"},
        {"from": "node_c", "to": "node_a"} # Creates the circular relationship
    ]
    
    # Assert validation failure
    with pytest.raises(ValueError) as excinfo:
        validator.validate_dag(circular_dag_nodes, circular_dag_edges)
        
    assert "Circular dependency detected" in str(excinfo.value)
```

### 1.2 Parametric Validation Verification

```python
import pytest
from src.workflow.validator import DAGValidator

def test_node_parameter_out_of_bounds():
    """
    Given an RSI Indicator Node with an out-of-bounds parameter configuration (length = -5)
    When evaluated by the DAGValidator
    Then validation must fail and return a list of parameter errors.
    """
    validator = DAGValidator()
    
    invalid_indicator_nodes = [
        {
            "id": "node_rsi",
            "type": "INDICATOR_CONDITION",
            "properties": {
                "indicator": "RSI",
                "parameters": {"length": -5} # Out-of-bounds length
            }
        }
    ]
    
    success, errors = validator.validate_parameters(invalid_indicator_nodes)
    
    assert success is False
    assert len(errors) == 1
    assert "length" in errors[0]["message"]
```

---

## 2. Platform Extensibility

To register a new custom node block template in the catalog:
1. **Extend BaseNode class**: Build target execution steps in `src/nodes/base_node.py`.
2. **Expose properties schema**: Define properties configurations matching type fields inside `config/validator_rules.json`.
3. **Register custom hooks**: Update the plugin registry in `src/plugins/plugin_registry.py` to add user extensions.
