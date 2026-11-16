#!/usr/bin/env python3
"""Enable the official MCP add-on inside Blender 5.2. Blender runs this file.

Host localhost, port 9876, autostart on, and the online-access preference the
add-on checks before it opens the local socket. This file does not confirm
the CCGS login.
"""
from __future__ import annotations

import os
import sys

try:
    import bpy
except ImportError:
    sys.stderr.write("blender_52_ccgs_setup.py uruchamia tylko Blender.\n")
    raise SystemExit(1)


def main() -> int:
    version = tuple(bpy.app.version[:2])
    print("CCGS_BLENDER_VERSION", bpy.app.version_string)
    if version != (5, 2):
        print("CCGS_BLENDER_WRONG_VERSION", bpy.app.version_string)
        return 2
    zip_path = os.environ.get("CCGS_BLENDER_ADDON_ZIP", "")
    if not zip_path or not os.path.isfile(zip_path):
        print("CCGS_BLENDER_INSTALL_FAILED missing zip")
        return 2
    prefs = bpy.context.preferences
    prefs.system.use_online_access = True
    result = bpy.ops.extensions.package_install_files(
        filepath=os.path.abspath(zip_path),
        repo="user_default",
        enable_on_install=True,
    )
    if "FINISHED" not in set(result):
        print("CCGS_BLENDER_INSTALL_FAILED", result)
        return 2
    module = next((key for key in prefs.addons.keys() if key == "mcp" or key.endswith(".mcp")), "")
    if not module:
        print("CCGS_BLENDER_INSTALL_FAILED addon not enabled")
        return 2
    addon = prefs.addons[module].preferences
    addon.host = "localhost"
    addon.port = 9876
    addon.use_autostart = True
    bpy.ops.wm.save_userpref()
    print("CCGS_BLENDER_CONFIGURED", module, addon.host, addon.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
