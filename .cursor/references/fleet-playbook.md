# Fleet Playbook

Run this playbook before any heavy or multi-agent operation (Phi, 2026-11-17). It turns heavy-compute-to-hub into steps. The hub limits and the clamp history are in hub-invariants.

## When it applies

Any multi-agent build, training run, sweep, large audit, test campaign or batch job.

## Steps

1. Inventory the fleet. Run this loop and read every line before you plan.

```
for h in hub mobile laptop laptop2; do echo "== $h"; ssh -o ConnectTimeout=6 -o BatchMode=yes $h 'nproc; free -g | sed -n 2p; uptime; tmux ls 2>&1 | head -20'; done
ssh hub '/usr/lib/wsl/lib/nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv; curl -s 127.0.0.1:11434/api/ps; ~/.local/bin/spin-up capacity'
```

2. Read the GPU result with care. Windows-side Ollama pins `qwen3:14b` (about 9.65 GB) and `nomic-embed-text` for the memory stack. Free GPU memory is often under 6 GB. Unloading the models breaks Letta and Graphiti extraction and needs Phi's go. Per-process GPU memory shows N/A under WSL.

3. Place each kind of work.
   - Model training of any length goes to the hub GPU.
   - CPU-bound simulation and sweeps go to the hub, within its free cores and RAM.
   - Test suites run by parallel builders, or longer than a minute, go to the hub.
   - A single quick test stays local.
   - Subagents that only read or search stay local. They spend API tokens and not local CPU.
   - Embedding and model inference go to the hub.

4. Size the campaign. The count of parallel processes is the minimum of three numbers. First, (free RAM minus an 8 GB reserve) divided by resident memory per process. Second, (free cores minus 4) divided by cores per process. Third, free GPU memory divided by GPU memory per process.

5. Measure before sizing. Time one short run on the target node first. A throughput estimate made before measuring was wrong by a factor of 9 on 2026-11-17. Never quote a duration from an estimate.

6. Announce the sizing line. It states what runs, how many items, the expected duration, CPU, RAM, GPU and VRAM footprint, and what it downloads.

7. Stage the code. `fleet-sync` converges only gestalt and artifacts. A project repo needs `rsync -a --exclude .venv --exclude runs <repo>/ hub:~/github/<repo>/` or a git remote.

8. Launch detached with `dispatch-launch`. Call it by full path, because `~/.local/bin` is not on PATH in a non-interactive ssh shell.

```
ssh hub '~/.local/bin/dispatch-launch --log <file> [--pidfile <file>] [--cwd <dir>] [--task-id <id>] -- <command>'
```

   A plain `ssh hub 'nohup ... &'` can hang the ssh client until the job ends. It happened twice on 2026-11-17. If you must avoid `dispatch-launch`, use `setsid` and redirect stdin, stdout and stderr. Use `spin-up` when a pool budget fits the job (small 2 cpu/4G, medium 4/8, large 8/16, gpu 6/16, pool 16 cpus, 32 GB, 1 GPU slot).

9. Watch with `watch-run`, never an inline loop ([[watcher-dry-run]]). Run each probe once by hand first and quote its exit code.

```
watch-run --id <id> --ok '<cmd>' --fail '<cmd>' --progress '<cmd>' --stall <s> --detach
```

10. Route subagent tests. Subagents run their Bash on the machine that launched them. A builder with `isolation: worktree` tests in a local worktree. To put its compute on the hub, name the host in its prompt, give it the rsync step from step 7, and give it an explicit test command of the form `ssh hub '<cmd>'`. Or dispatch the whole job to the resident seat `resident-hub` and pair it with `dispatch-watch`. See [[proactive-parallelism]].

11. Spawn a planner subagent for any campaign larger than a handful of runs. Give it the inventory output and the placement rules. It returns a proposed allocation, and you approve it before launch.

12. Report from files. Pull the log back with `scp` and report from the file, not the dispatch ([[no-unverified-claims]]).

13. Clean up. Stop what you started, remove staged copies, and say what you left running ([[resource-cleanup]]).
