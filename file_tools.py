import os


def list_project_files(base_path="."):
    try:
        files = []
        for name in os.listdir(base_path):
            if os.path.isfile(os.path.join(base_path, name)):
                files.append(name)
        return {"ok": True, "files": sorted(files)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def read_text_file(filename, max_chars=4000):
    if not os.path.exists(filename):
        return {"ok": False, "error": f"{filename} not found"}

    try:
        with open(filename, "r", encoding="utf-8") as f:
            content = f.read(max_chars)
        return {"ok": True, "filename": filename, "content": content}
    except Exception as e:
        return {"ok": False, "error": str(e)}