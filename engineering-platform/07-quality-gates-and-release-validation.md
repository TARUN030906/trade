# Testing, QA, Documentation, & Engineering — Quality Gates

> Pytest quality gates tests, link validation engines assertions, and release validation checklists.

---

## 1. Automated Integration & Testing

The quality gate evaluation checks, coverage thresholds, and link verification pipelines are tested using our pytest suite.

### 1.1 Quality Gates Threshold Verification

```python
import pytest
from src.qa.gates_evaluator import QualityGateEvaluator

def test_quality_gates_threshold_evaluations():
    """
    Given a completed pipeline metrics summary payload
    When evaluated by the QualityGateEvaluator
    Then the evaluator must reject releases that fail to meet coverage or check targets.
    """
    evaluator = QualityGateEvaluator()
    
    # Configure mock metrics exceeding thresholds
    failing_metrics = {
        "unit_coverage_pct": 82.5,  # Requires >= 85%
        "complexity_violations": 0,
        "security_vulns_critical": 0
    }
    
    # Configure mock passing metrics
    passing_metrics = {
        "unit_coverage_pct": 89.0,
        "complexity_violations": 0,
        "security_vulns_critical": 0
    }
    
    # Evaluate gates status
    assert evaluator.evaluate_gates(failing_metrics) is False
    assert evaluator.evaluate_gates(passing_metrics) is True
```

### 1.2 Documentation Link Integrity Verification

```python
import pytest
from src.qa.doc_verifier import DocumentationVerifier

def test_documentation_markdown_links_resolver():
    """
    Given a path to a system documentation catalog file
    When parsed by the DocumentationVerifier
    Then the verifier must log errors for broken page redirects or invalid file links.
    """
    verifier = DocumentationVerifier()
    
    mock_filepath = "/docs/manual/developer-guide.md"
    
    # Mock file parsing returning a list of links
    with pytest.MonkeyPatch().context() as mp:
        mp.setattr("src.qa.doc_verifier.read_md_links", lambda path: ["/docs/adrs/0001-setup.md", "/invalid-path.md"])
        mp.setattr("src.qa.doc_verifier.path_exists", lambda path: path == "/docs/adrs/0001-setup.md")
        
        is_valid, broken_links = verifier.verify_linkages(mock_filepath)
        
        # Verify invalid path is flagged
        assert is_valid is False
        assert "/invalid-path.md" in broken_links
```

---

## 2. Release Validation Checklist

Before a build can be promoted to Production, the release flow requires:
1. **Quality Gates Approval**: Automated tests, lint checks, and security scans must pass.
2. **Telemetry Validation**: Verification that the staging environment shows no CPU or database latency spikes.
3. **Audit and Compliance Verification**: Confirmation that the automated GDPR deletion scripts execute successfully and cleanup accounts.
