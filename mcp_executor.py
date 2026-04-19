from mcp_registry import TOOL_REGISTRY


def execute_tool(tool_name, *args, **kwargs):
    if tool_name not in TOOL_REGISTRY:
        return {
            "status": "error",
            "result": f"Tool '{tool_name}' not found"
        }

    try:
        tool_fn = TOOL_REGISTRY[tool_name]
        output = tool_fn(*args, **kwargs)

        # إذا رجعات dict وفيها result نخليوها
        if isinstance(output, dict):
            if "result" not in output:
                # نحاول نعمرو result من شي keys معروفين
                output["result"] = (
                    output.get("text")
                    or output.get("memory")
                    or output.get("response")
                    or str(output)
                )
            return output

        # إذا رجعات string ولا type آخر
        return {
            "status": "success",
            "result": output
        }

    except Exception as e:
        return {
            "status": "error",
            "result": str(e)
        }