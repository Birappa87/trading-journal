"""Entry point: python main.py or uv run python main.py"""
import subprocess, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
subprocess.run(["streamlit", "run", "traderlog/app.py"] + sys.argv[1:])
