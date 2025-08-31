import subprocess
import os
import sys

def run_command(command, working_dir):
    print(f"\nRunning command: {' '.join(command)}")
    result = subprocess.run(command, cwd=working_dir, capture_output=True, text=True, encoding='utf-8')
    if result.returncode != 0:
        print(f"Command failed with exit code {result.returncode}")
        print(f"Stderr: {result.stderr}")
        print(f"Stdout: {result.stdout}")
        sys.exit(1)
    print(result.stdout)
    print(result.stderr)
    return result

def main():
    print("Starting Rajasthan Voice Tour Guide Migration Validation...")
    
    backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
    scripts_dir = os.path.join(os.path.dirname(__file__), 'scripts')
    alembic_ini_path = os.path.join(backend_dir, 'migrations', 'alembic.ini')

    print("1. Checking Alembic Status...")
    run_command(['alembic', '-c', alembic_ini_path, 'current'], working_dir=backend_dir)

    print("2. Validating Model Integration...")
    run_command(['python', os.path.join(scripts_dir, 'migration_validation.py')], working_dir=backend_dir)

    print("3. Running Migration Tests...")
    run_command(['pytest', 'tests/test_migration_integrity.py', '-v'], working_dir=backend_dir)

    print("All migration checks passed! Ready for production deployment.")

if __name__ == "__main__":
    main()

