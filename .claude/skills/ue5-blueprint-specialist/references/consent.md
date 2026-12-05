# Zgoda przy Blueprintach i kompilacji

`bAutoApproveScripts` in the UnrealClaude settings stays `false`. Running a script, a console command, and Live Coding ask the user in the editor.

The Blueprint / C++ boundary is in the skill `ue-bp-cpp-boundary`. This package does not replace it. It only says when a graph may be touched: after reading the approved state and after consent to write.
