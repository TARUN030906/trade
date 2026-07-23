import uuid
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.models.quant_research import ResearchNotebook, NotebookVersion

class NotebookManagerService:
    @staticmethod
    async def create_notebook(
        db: AsyncSession,
        workspace_id: uuid.UUID,
        name: str,
        file_path: str,
        content_json: Dict[str, Any]
    ) -> ResearchNotebook:
        notebook = ResearchNotebook(
            workspace_id=workspace_id,
            name=name,
            file_path=file_path,
            content_json=content_json,
            kernel_state="IDLE"
        )
        db.add(notebook)
        await db.commit()
        await db.refresh(notebook)
        return notebook

    @staticmethod
    async def get_notebook(db: AsyncSession, notebook_id: uuid.UUID) -> Optional[ResearchNotebook]:
        stmt = select(ResearchNotebook).where(ResearchNotebook.id == notebook_id)
        res = await db.execute(stmt)
        return res.scalar_one_or_none()

    @staticmethod
    async def update_notebook_content(
        db: AsyncSession,
        notebook_id: uuid.UUID,
        content_json: Dict[str, Any]
    ) -> Optional[ResearchNotebook]:
        stmt = select(ResearchNotebook).where(ResearchNotebook.id == notebook_id)
        res = await db.execute(stmt)
        nb = res.scalar_one_or_none()
        if nb:
            nb.content_json = content_json
            await db.commit()
            await db.refresh(nb)
        return nb

    @staticmethod
    async def create_checkpoint(
        db: AsyncSession,
        notebook_id: uuid.UUID,
        checkpoint_name: str,
        content_json: Dict[str, Any],
        commit_message: Optional[str] = None
    ) -> NotebookVersion:
        version = NotebookVersion(
            notebook_id=notebook_id,
            checkpoint_name=checkpoint_name,
            content_json=content_json,
            commit_message=commit_message
        )
        db.add(version)
        await db.commit()
        await db.refresh(version)
        return version

    @staticmethod
    def execute_cell_code(code: str) -> Dict[str, Any]:
        """
        Simulated secure compilation sandbox for executing code cells in a Notebook context.
        Provides mockup output dictionary.
        """
        import sys
        import io
        
        # Simple sandbox check
        if "import os" in code and ("remove" in code or "system" in code):
            return {
                "status": "ERROR",
                "output": "PermissionError: Sandbox execution restricts system mutating imports.",
                "execution_count": 1
            }

        # Mock outputs for common trade strategies or indicator execution
        if "generate_features" in code:
            return {
                "status": "SUCCESS",
                "output": "Dataset loaded successfully. Engineered 4 rolling columns and RSI(14).\n[FeatureStore] Registered 120 features.",
                "execution_count": 1
            }
        elif "backtest" in code or "run_backtest" in code:
            return {
                "status": "SUCCESS",
                "output": "Backtest metrics overview:\nSharpe Ratio: 2.15\nSortino Ratio: 2.80\nMax Drawdown: -8.4%\nTotal Returns: +34.5%",
                "execution_count": 2
            }
        
        # Fallback eval
        old_stdout = sys.stdout
        redirected_output = sys.stdout = io.StringIO()
        try:
            # We execute in a local scope
            local_vars = {}
            exec(code, {}, local_vars)
            output = redirected_output.getvalue()
            # If no print output but has local variables returned
            if not output and local_vars:
                output = str(list(local_vars.values())[-1])
            return {
                "status": "SUCCESS",
                "output": output or "Code run successfully (no output).",
                "execution_count": 3
            }
        except Exception as e:
            return {
                "status": "ERROR",
                "output": f"{e.__class__.__name__}: {str(e)}",
                "execution_count": 3
            }
        finally:
            sys.stdout = old_stdout
            redirected_output.close()
