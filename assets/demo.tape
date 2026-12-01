# assets/demo.tape — 20-second Before vs. After Proof for remote-processing
Output assets/demo.gif
Output assets/demo.mp4

Set Shell "bash"
Set FontSize 16
Set Width 1200
Set Height 680
Set Padding 24
Set Theme "Catppuccin Mocha"
Set TypingSpeed 45ms
Set Framerate 30

# Beat 1: Run deterministic pre-flight verification
Type "# 1. Run deterministic pre-flight verification"
Enter
Sleep 600ms
Type "python3 scripts/verify_remote_processing.py --check-all"
Enter
Sleep 3500ms

# Beat 2: Dry-run task dispatch with 4-tier model fallback waterfall
Type "# 2. Dry-run task dispatch with automatic model waterfall"
Enter
Sleep 600ms
Type "python3 scripts/remote_dispatcher.py --task 'Run repository security audit' --dry-run"
Enter
Sleep 4000ms
