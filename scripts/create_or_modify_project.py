#!/usr/bin/env python3
"""
logi.CAD 3 Project Management Script

Usage:
  Create:  python create_or_modify_project.py <ProjectName> [TemplateName] [Port]
  Modify:  python create_or_modify_project.py --modify <TargetFilePath> <ReplacementFile> [Port]
  Delete:  python create_or_modify_project.py --delete <TargetFilePath> [Port]

Requirements:
  - Set LC3_HOME environment variable to LC3 installation root
  - Example: export LC3_HOME="/opt/LC3_03020"

Notes:
  - Script auto-switches to repo root (parent of /scripts)
  - Workspace is created under repo root: <repo_root>/<ProjectName>
  - log4j.xml expected at repo root
"""

import os
import sys
import subprocess
import time
import argparse
from pathlib import Path


def check_requirements():
    """Check if all required components are available."""
    lc3_home = os.environ.get('LC3_HOME')
    if not lc3_home:
        print("ERROR: LC3_HOME is not set. Please set LC3_HOME to your logi.CAD 3 installation folder.")
        print("Example: export LC3_HOME='/opt/LC3_03020'")
        return False
    
    logicad_exe = Path(lc3_home) / "logiCAD3.exe"
    cmdjar = Path(lc3_home) / "util" / "com.logicals.lc3.command.jar"
    java_exe = Path(lc3_home) / "jre" / "bin" / "java.exe"
    
    if not logicad_exe.exists():
        print(f"ERROR: logiCAD3.exe not found at '{logicad_exe}'.")
        return False
    
    if not cmdjar.exists():
        print(f"ERROR: Command JAR not found at '{cmdjar}'.")
        return False
    
    if not java_exe.exists():
        print(f"ERROR: Java runtime not found at '{java_exe}'.")
        return False
    
    return True


def get_repo_root():
    """Get the repository root directory (parent of scripts folder)."""
    script_dir = Path(__file__).parent
    repo_root = script_dir.parent
    return repo_root


def start_logicad(workspace_path, port, log4j_param=None):
    """Start logi.CAD 3 IDE."""
    lc3_home = os.environ.get('LC3_HOME')
    logicad_exe = Path(lc3_home) / "logiCAD3.exe"
    
    cmd = [
        str(logicad_exe),
        "-nl", "en",
        "-data", str(workspace_path),
        "-nosplash",
        "-vmargs",
        "-Dlicenseaccepted=true",
        "-Dosgi.requiredJavaVersion=1.8",
        "-DLC3useRTS3MetaData=true",
        "-Xms256m",
        "-Xmx6144m",
        f"-Dlc3.serverport={port}"
    ]
    
    if log4j_param:
        cmd.append(log4j_param)
    
    print(f"=== Starting logi.CAD 3 (port {port}) ===")
    print(f"Executing: {' '.join(cmd)}")
    
    # Start the process in background
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # Wait for IDE to start (adjust sleep time if needed)
    print("Waiting for IDE to start...")
    time.sleep(10)
    
    return process


def shutdown_logicad(port):
    """Shutdown logi.CAD 3 IDE."""
    lc3_home = os.environ.get('LC3_HOME')
    java_exe = Path(lc3_home) / "jre" / "bin" / "java.exe"
    cmdjar = Path(lc3_home) / "util" / "com.logicals.lc3.command.jar"
    
    print("=== Shutting down logi.CAD 3 ===")
    cmd = [str(java_exe), "-jar", str(cmdjar), "-port", str(port), "-shutdown"]
    
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        print(f"Warning: Failed to shutdown IDE: {e}")


def create_project(project_name, template_name, port, workspace_path):
    """Create a new project."""
    lc3_home = os.environ.get('LC3_HOME')
    java_exe = Path(lc3_home) / "jre" / "bin" / "java.exe"
    cmdjar = Path(lc3_home) / "util" / "com.logicals.lc3.command.jar"
    
    # Create workspace directory if it doesn't exist
    workspace_path.mkdir(exist_ok=True)
    
    # Start IDE
    process = start_logicad(workspace_path, port)
    
    try:
        print(f"=== Creating project '{project_name}' with template '{template_name}' ===")
        
        cmd = [
            str(java_exe), "-jar", str(cmdjar),
            "-port", str(port),
            "--createProject",
            "-projectName", project_name,
            "-targetPath", str(workspace_path),
            "-templateName", template_name
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.stdout:
            print("Output:", result.stdout)
        if result.stderr:
            print("Errors:", result.stderr)
        
        return result.returncode
        
    finally:
        shutdown_logicad(port)
        if process:
            process.terminate()


def modify_project(target_file_path, replacement_file, port, repo_root):
    """Modify a project file."""
    lc3_home = os.environ.get('LC3_HOME')
    java_exe = Path(lc3_home) / "jre" / "bin" / "java.exe"
    cmdjar = Path(lc3_home) / "util" / "com.logicals.lc3.command.jar"
    
    # Start IDE
    process = start_logicad(repo_root, port)
    
    try:
        print("=== Modifying file ===")
        
        cmd = [
            str(java_exe), "-jar", str(cmdjar),
            "-port", str(port),
            "--modifyProject",
            "-targetFilePath", target_file_path,
            "-sourceFilePath", replacement_file,
            "-binary"
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.stdout:
            print("Output:", result.stdout)
        if result.stderr:
            print("Errors:", result.stderr)
        
        return result.returncode
        
    finally:
        shutdown_logicad(port)
        if process:
            process.terminate()


def delete_project_file(target_file_path, port, repo_root):
    """Delete a project file."""
    lc3_home = os.environ.get('LC3_HOME')
    java_exe = Path(lc3_home) / "jre" / "bin" / "java.exe"
    cmdjar = Path(lc3_home) / "util" / "com.logicals.lc3.command.jar"
    
    # Start IDE
    process = start_logicad(repo_root, port)
    
    try:
        print("=== Deleting file ===")
        
        cmd = [
            str(java_exe), "-jar", str(cmdjar),
            "-port", str(port),
            "--removeProjectFile",
            "-targetFilePath", target_file_path
        ]
        
        print(f"Executing: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.stdout:
            print("Output:", result.stdout)
        if result.stderr:
            print("Errors:", result.stderr)
        
        return result.returncode
        
    finally:
        shutdown_logicad(port)
        if process:
            process.terminate()


def main():
    parser = argparse.ArgumentParser(description='logi.CAD 3 Project Management Script')
    parser.add_argument('--modify', action='store_true', help='Modify mode')
    parser.add_argument('--delete', action='store_true', help='Delete mode')
    parser.add_argument('args', nargs='*', help='Arguments for the operation')
    
    args = parser.parse_args()
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Get repo root and change to it
    repo_root = get_repo_root()
    os.chdir(repo_root)
    
    # Check for log4j.xml
    log4j_config = repo_root / "log4j.xml"
    log4j_param = None
    if log4j_config.exists():
        log4j_param = f"-Dlog4j.configuration=file:{log4j_config}"
    else:
        print("WARN: log4j.xml not found at repo root. Proceeding without explicit logging config.")
    
    # Default port
    port = 50055
    
    if args.modify:
        # MODIFY MODE
        if len(args.args) < 2:
            print("ERROR: TargetFilePath and ReplacementFile are required for modify mode.")
            sys.exit(1)
        
        target_file_path = args.args[0]
        replacement_file = args.args[1]
        
        if len(args.args) > 2:
            port = int(args.args[2])
        
        exit_code = modify_project(target_file_path, replacement_file, port, repo_root)
        sys.exit(exit_code)
        
    elif args.delete:
        # DELETE MODE
        if len(args.args) < 1:
            print("ERROR: TargetFilePath is required for delete mode.")
            sys.exit(1)
        
        target_file_path = args.args[0]
        
        if len(args.args) > 1:
            port = int(args.args[1])
        
        exit_code = delete_project_file(target_file_path, port, repo_root)
        sys.exit(exit_code)
        
    else:
        # CREATE MODE
        if len(args.args) < 1:
            print("ERROR: ProjectName is required for create mode.")
            sys.exit(1)
        
        project_name = args.args[0]
        template_name = args.args[1] if len(args.args) > 1 else "logi.CAD 3 Project"
        
        if len(args.args) > 2:
            port = int(args.args[2])
        
        workspace_path = repo_root / project_name
        exit_code = create_project(project_name, template_name, port, workspace_path)
        sys.exit(exit_code)


if __name__ == "__main__":
    main()