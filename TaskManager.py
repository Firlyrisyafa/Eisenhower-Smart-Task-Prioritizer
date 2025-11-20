# task_manager.py
import json
import os
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional

class Priority(Enum):
    """Enum untuk 4 kuadran Eisenhower"""
    URGENT_IMPORTANT = 1      # Kuadran 1: Lakukan segera
    NOT_URGENT_IMPORTANT = 2  # Kuadran 2: Jadwalkan
    URGENT_NOT_IMPORTANT = 3  # Kuadran 3: Delegasikan
    NOT_URGENT_NOT_IMPORTANT = 4  # Kuadran 4: Hapus

class TaskStatus(Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class TaskManager:
    def __init__(self, data_file: str = "tasks.json"):
        self.data_file = data_file
        self.tasks: List[Dict] = []
        self.load_tasks()
    
    def load_tasks(self):
        """Memuat tugas dari file JSON"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.tasks = json.load(f)
                print(f"✓ Memuat {len(self.tasks)} tugas yang tersimpan")
            except (json.JSONDecodeError, KeyError):
                print("⚠ File data rusak, membuat data baru")
                self.tasks = []
        else:
            self.tasks = []
    
    def save_tasks(self):
        """Menyimpan tugas ke file JSON"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.tasks, f, indent=2, ensure_ascii=False)
    
    def add_task(self, description: str, priority: Priority, 
                 due_date: Optional[str] = None, category: str = "Umum"):
        """Menambah tugas baru"""
        task = {
            'id': len(self.tasks) + 1,
            'description': description,
            'priority': priority.value,
            'category': category,
            'status': TaskStatus.PENDING.value,
            'created_at': datetime.now().isoformat(),
            'completed_at': None,
            'due_date': due_date,
            'notes': ""
        }
        self.tasks.append(task)
        self.save_tasks()
        
        print(f"\n✓ Tugas ditambahkan:")
        print(f"  ID: {task['id']}")
        print(f"  Deskripsi: {description}")
        print(f"  Prioritas: {priority.name.replace('_', ' ').title()}")
        print(f"  Kategori: {category}")
        if due_date:
            print(f"  Tenggat: {due_date}")
    
    def get_eisenhower_matrix(self) -> Dict[Priority, List[Dict]]:
        """Mengelompokkan tugas berdasarkan kuadran Eisenhower"""
        matrix = {priority: [] for priority in Priority}
        
        for task in self.tasks:
            if task['status'] == TaskStatus.PENDING.value:
                priority = Priority(task['priority'])
                matrix[priority].append(task)
        
        return matrix
    
    def display_matrix(self):
        """Menampilkan Eisenhower Matrix dalam format visual"""
        matrix = self.get_eisenhower_matrix()
        
        print("\n" + "="*80)
        print("EISENHOWER PRODUCTIVITY MATRIX".center(80))
        print("="*80)
        
        # Header
        print("\n" + " " * 30 + "URGENT".center(20) + "NOT URGENT".center(20))
        print(" " * 30 + "─" * 40)
        
        # Baris IMPORTANT
        important_urgent = matrix[Priority.URGENT_IMPORTANT]
        important_not_urgent = matrix[Priority.NOT_URGENT_IMPORTANT]
        
        print("IMPORTANT".ljust(30) + "│", end="")
        self._print_quadrant(important_urgent, "DO FIRST")
        print("│", end="")
        self._print_quadrant(important_not_urgent, "SCHEDULE")
        print()
        
        print(" " * 30 + "─" * 40)
        
        # Baris NOT IMPORTANT
        not_important_urgent = matrix[Priority.URGENT_NOT_IMPORTANT]
        not_important_not_urgent = matrix[Priority.NOT_URGENT_NOT_IMPORTANT]
        
        print("NOT IMPORTANT".ljust(30) + "│", end="")
        self._print_quadrant(not_important_urgent, "DELEGATE")
        print("│", end="")
        self._print_quadrant(not_important_not_urgent, "ELIMINATE")
        print()
        
        print("─" * 80)
    
    def _print_quadrant(self, tasks: List[Dict], label: str):
        """Helper untuk menampilkan satu kuadran"""
        if not tasks:
            print(f" {label:^18} ", end="")
        else:
            count = len(tasks)
            overdue = len([t for t in tasks if self._is_overdue(t)])
            status = f"{count} task"
            if overdue > 0:
                status += f" ({overdue} overdue)"
            print(f" {status:^18} ", end="")
    
    def _is_overdue(self, task: Dict) -> bool:
        """Cek apakah tugas sudah melewati tenggat"""
        if not task.get('due_date'):
            return False
        try:
            due_date = datetime.fromisoformat(task['due_date'])
            return due_date.date() < datetime.now().date()
        except ValueError:
            return False
    
    def list_tasks_by_priority(self, priority: Optional[Priority] = None):
        """Menampilkan tugas berdasarkan prioritas"""
        if priority:
            tasks = [t for t in self.tasks if t['priority'] == priority.value]
            title = f"Tugas {priority.name.replace('_', ' ').title()}"
        else:
            tasks = self.tasks
            title = "Semua Tugas"
        
        print(f"\n{title}")
        print("─" * 60)
        
        for task in tasks:
            status_icon = "✓" if task['status'] == 'completed' else "◯"
            priority_name = Priority(task['priority']).name.replace('_', ' ').title()
            
            print(f"{status_icon} [{task['id']}] {task['description']}")
            print(f"   Prioritas: {priority_name} | Kategori: {task['category']}")
            print(f"   Dibuat: {self._format_date(task['created_at'])}")
            
            if task['due_date']:
                overdue = " ⚠ OVERDUE" if self._is_overdue(task) else ""
                print(f"   Tenggat: {task['due_date']}{overdue}")
            
            if task['notes']:
                print(f"   Catatan: {task['notes']}")
            
            print()
    
    def _format_date(self, date_string: str) -> str:
        """Format tanggal menjadi lebih readable"""
        try:
            dt = datetime.fromisoformat(date_string)
            return dt.strftime("%d/%m/%Y %H:%M")
        except ValueError:
            return date_string
    
    def complete_task(self, task_id: int):
        """Menandai tugas sebagai selesai"""
        for task in self.tasks:
            if task['id'] == task_id:
                if task['status'] == TaskStatus.COMPLETED.value:
                    print(f"⚠ Tugas {task_id} sudah selesai sebelumnya")
                    return
                
                task['status'] = TaskStatus.COMPLETED.value
                task['completed_at'] = datetime.now().isoformat()
                self.save_tasks()
                print(f"✓ Tugas '{task['description']}' ditandai selesai!")
                return
        
        print(f"❌ Tugas dengan ID {task_id} tidak ditemukan")
    
    def add_notes(self, task_id: int, notes: str):
        """Menambah catatan untuk tugas"""
        for task in self.tasks:
            if task['id'] == task_id:
                task['notes'] = notes
                self.save_tasks()
                print(f"✓ Catatan ditambahkan ke tugas {task_id}")
                return
        print(f"❌ Tugas dengan ID {task_id} tidak ditemukan")
    
    def get_statistics(self):
        """Menampilkan statistik produktivitas"""
        total = len(self.tasks)
        completed = len([t for t in self.tasks if t['status'] == 'completed'])
        pending = total - completed
        
        matrix = self.get_eisenhower_matrix()
        overdue_count = sum(len([t for t in tasks if self._is_overdue(t)]) 
                          for tasks in matrix.values())
        
        print("\n" + "📊 STATISTIK PRODUKTIVITAS".center(50))
        print("─" * 50)
        print(f"Total Tugas: {total}")
        print(f"Selesai: {completed} ({completed/total*100:.1f}%)" if total > 0 else "Selesai: 0")
        print(f"Pending: {pending}")
        print(f"Overdue: {overdue_count}")
        
        print("\nDistribusi Prioritas:")
        for priority in Priority:
            count = len(matrix[priority])
            total_pending = sum(len(matrix[p]) for p in Priority)
            percentage = count/total_pending*100 if total_pending > 0 else 0
            print(f"  {priority.name.replace('_', ' ').title():25} {count:2} task ({percentage:5.1f}%)")

class CLIInterface:
    """Class untuk menangani antarmuka pengguna"""

    def __init__(self):
        self.manager = TaskManager()
        self.running = False
    
    def clear_screen(self):
        """Membersihkan layar terminal"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_menu(self):
        """Menampilkan menu utama"""
        print("\n" + "="*50)
        print("EISENHOWER TASK MANAGER".center(50))
        print("="*50)
        print("1. 📝 Tambah Tugas Baru")
        print("2. 📊 Tampilkan Eisenhower Matrix")
        print("3. 📋 List Tugas by Prioritas")
        print("4. ✅ Tandai Tugas Selesai")
        print("5. 📝 Tambah Catatan Tugas")
        print("6. 📈 Statistik Produktivitas")
        print("7. 🗑  Hapus Tugas")
        print("8. 🚪 Keluar")
        print("-"*50)
    
    def get_priority_choice(self):
        """Mendapatkan pilihan prioritas dari user"""
        print("\nPilih Prioritas:")
        for i, priority in enumerate(Priority, 1):
            print(f"{i}. {priority.name.replace('_', ' ').title()}")
        
        while True:
            try:
                choice = int(input("Pilihan (1-4): "))
                if 1 <= choice <= 4:
                    return list(Priority)[choice-1]
                print("❌ Masukkan angka 1-4")
            except ValueError:
                print("❌ Masukkan angka yang valid")
    
    def add_task_flow(self):
        """Flow untuk menambah tugas baru"""
        print("\n" + "➕ TAMBAH TUGAS BARU".center(50))
        print("-"*50)
        
        description = input("Deskripsi tugas: ").strip()
        if not description:
            print("❌ Deskripsi tidak boleh kosong")
            return
        
        priority = self.get_priority_choice()
        
        category = input("Kategori (opsional, default 'Umum'): ").strip()
        category = category if category else "Umum"
        
        due_date = input("Tanggal tenggat (YYYY-MM-DD, opsional): ").strip()
        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                print("❌ Format tanggal salah, menggunakan YYYY-MM-DD")
                due_date = None
        
        self.manager.add_task(description, priority, due_date, category)
    
    def run(self):
        """Menjalankan aplikasi utama"""
        self.clear_screen()
        self.running = True
        
        print("🎯 Selamat datang di Eisenhower Task Manager!")
        print("   Kelola tugas berdasarkan prioritas dengan metode Eisenhower Matrix")
        
        while self.running:
            self.display_menu()
            
            try:
                choice = input("Pilih menu (1-8): ").strip()
                
                if choice == '1':
                    self.add_task_flow()
                elif choice == '2':
                    self.manager.display_matrix()
                elif choice == '3':
                    print("\nList Tugas:")
                    print("1. Semua Tugas")
                    for i, priority in enumerate(Priority, 2):
                        print(f"{i}. {priority.name.replace('_', ' ').title()}")
                    
                    sub_choice = input("Pilihan: ").strip()
                    if sub_choice == '1':
                        self.manager.list_tasks_by_priority()
                    elif sub_choice in ['2','3','4','5']:
                        priority = list(Priority)[int(sub_choice)-2]
                        self.manager.list_tasks_by_priority(priority)
                    else:
                        print("❌ Pilihan tidak valid")
                elif choice == '4':
                    task_id = int(input("ID tugas yang selesai: "))
                    self.manager.complete_task(task_id)
                elif choice == '5':
                    task_id = int(input("ID tugas: "))
                    notes = input("Catatan: ")
                    self.manager.add_notes(task_id, notes)
                elif choice == '6':
                    self.manager.get_statistics()
                elif choice == '7':
                    print("⚠ Fitur hapus tugas dalam pengembangan")
                elif choice == '8':
                    self.running = False
                    print("👋 Terima kasih telah menggunakan Task Manager!")
                else:
                    print("❌ Pilihan tidak valid")
                
                if choice != '8':
                    input("\n↵ Tekan Enter untuk melanjutkan...")
                    self.clear_screen()
            
            except ValueError:
                print("❌ Masukkan angka yang valid")
                input("\n↵ Tekan Enter untuk melanjutkan...")
                self.clear_screen()
            except KeyboardInterrupt:
                print("\n\n👋 Program dihentikan oleh pengguna")
                self.running = False

def main():
    """Fungsi utama"""
    app = CLIInterface()
    app.run()

if __name__ == "__main__":
    main()
