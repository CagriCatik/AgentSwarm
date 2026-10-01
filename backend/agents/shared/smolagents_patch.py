"""Patch smolagents to gracefully accept arbitrary structured kwargs in final_answer."""

import smolagents
import smolagents.tools
import smolagents.agents

_orig_validate = smolagents.tools.validate_tool_arguments


def _patched_validate(tool, arguments):
    if getattr(tool, "name", "") == "final_answer":
        return
    return _orig_validate(tool, arguments)


smolagents.tools.validate_tool_arguments = _patched_validate
smolagents.agents.validate_tool_arguments = _patched_validate
smolagents.FinalAnswerTool.skip_forward_signature_validation = True
smolagents.FinalAnswerTool.forward = lambda self, *a, **kw: kw.get("answer", kw if kw else (a[0] if a else None))
