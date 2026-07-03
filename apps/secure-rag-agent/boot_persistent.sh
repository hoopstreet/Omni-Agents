#!/bin/bash
# Using tmux allows scripts to execute indefinitely regardless of Cloud Shell connectivity status
if ! command -v tmux &> /dev/null; then
    sudo apt-get update && sudo apt-get install -y tmux
fi

echo "Spinning up persistent background agent channel..."
tmux new-session -d -s omni_agent_session 'python3 src/agent_runtime.py'
echo "Agent background session started successfully. View logs using: tmux attach -t omni_agent_session"
