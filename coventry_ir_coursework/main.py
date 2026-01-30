import os
import subprocess
import sys
import time

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    clear_screen()
    print("========================================================")
    print("      Coventry University IR Coursework Launcher")
    print("========================================================")

def run_script(script_name, cwd):
    print(f"\n[INFO] Running {script_name}...")
    try:
        # Use sys.executable to ensure we use the same python interpreter
        result = subprocess.run([sys.executable, script_name], cwd=cwd)
        if result.returncode != 0:
            print(f"\n[ERROR] {script_name} exited with error code {result.returncode}")
        else:
            print(f"\n[SUCCESS] {script_name} finished successfully.")
    except Exception as e:
        print(f"\n[EXCEPTION] Failed to run {script_name}: {e}")
    
    input("\nPress Enter to return to menu...")

def main_menu():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    task1_dir = os.path.join(base_dir, 'task1_search_engine')
    task2_dir = os.path.join(base_dir, 'task2_document_classification')

    while True:
        print_header()
        print("Select an operation:")
        print("\n--- Task 1: Vertical Search Engine ---")
        print("1. Run Crawler (Fetch Data)")
        print("2. Run Indexer (Build Index)")
        print("3. Start Search Engine (Interactive)")
        
        print("\n--- Task 2: Document Classification ---")
        print("4. Train Model & Evaluate")
        print("5. Predict (Interactive)")
        
        print("\n--- Other ---")
        print("6. Install Requirements")
        print("0. Exit")
        
        choice = input("\nEnter choice (0-6): ").strip()
        
        if choice == '1':
            run_script('crawler.py', task1_dir)
        elif choice == '2':
            run_script('indexer.py', task1_dir)
        elif choice == '3':
            run_script('search.py', task1_dir)
        elif choice == '4':
            # Run training and evaluation sequentially
            print(f"\n[INFO] Training Model...")
            subprocess.run([sys.executable, 'train_classifier.py'], cwd=task2_dir)
            print(f"\n[INFO] Evaluating Model...")
            run_script('evaluate_classifier.py', task2_dir)
        elif choice == '5':
            run_script('predict.py', task2_dir)
        elif choice == '6':
            print(f"\n[INFO] Installing requirements...")
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], cwd=base_dir)
            subprocess.run([sys.executable, '-m', 'nltk.downloader', 'punkt', 'stopwords', 'wordnet'], cwd=base_dir)
            input("\nPress Enter to return to menu...")
        elif choice == '0':
            print("\nExiting...")
            break
        else:
            input("\nInvalid choice. Press Enter to try again...")

if __name__ == "__main__":
    main_menu()
