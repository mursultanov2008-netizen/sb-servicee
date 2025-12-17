using System;
using System.Drawing;
using System.Windows.Forms;

namespace TextFileDatabaseApp
{
    public partial class Form1 : Form
    {
        private TextFileDatabase database;
        
        public Form1()
        {
            InitializeComponent();
            database = new TextFileDatabase();
            LoadRecords();
            UpdateStatus();
        }
        
        private void InitializeComponent()
        {
            // Настройка формы
            this.Text = "Текстовая база данных";
            this.Size = new Size(800, 600);
            this.StartPosition = FormStartPosition.CenterScreen;
            
            // Панель ввода данных
            var panelInput = new Panel
            {
                Dock = DockStyle.Top,
                Height = 150,
                BorderStyle = BorderStyle.FixedSingle
            };
            
            // Поля ввода
            var lblName = new Label { Text = "Имя:", Location = new Point(10, 20), Width = 100 };
            var txtName = new TextBox { Location = new Point(120, 20), Width = 200 };
            
            var lblEmail = new Label { Text = "Email:", Location = new Point(10, 50), Width = 100 };
            var txtEmail = new TextBox { Location = new Point(120, 50), Width = 200 };
            
            var lblPhone = new Label { Text = "Телефон:", Location = new Point(10, 80), Width = 100 };
            var txtPhone = new TextBox { Location = new Point(120, 80), Width = 200 };
            
            // Кнопки
            var btnAdd = new Button 
            { 
                Text = "Добавить", 
                Location = new Point(350, 20),
                BackColor = Color.LightGreen
            };
            
            var btnSearch = new Button 
            { 
                Text = "Поиск", 
                Location = new Point(350, 50) 
            };
            
            var btnClearForm = new Button 
            { 
                Text = "Очистить форму", 
                Location = new Point(350, 80) 
            };
            
            // Поле поиска
            var txtSearch = new TextBox 
            { 
                PlaceholderText = "Введите имя для поиска...",
                Location = new Point(450, 50),
                Width = 200
            };
            
            // DataGridView для отображения записей
            dataGridView = new DataGridView
            {
                Dock = DockStyle.Fill,
                ReadOnly = true,
                AllowUserToAddRows = false,
                SelectionMode = DataGridViewSelectionMode.FullRowSelect
            };
            
            // Панель статуса
            statusLabel = new Label
            {
                Dock = DockStyle.Bottom,
                Height = 30,
                TextAlign = ContentAlignment.MiddleLeft,
                BorderStyle = BorderStyle.FixedSingle,
                BackColor = Color.LightGray
            };
            
            // Добавление элементов на форму
            panelInput.Controls.AddRange(new Control[] 
            {
                lblName, txtName, lblEmail, txtEmail, lblPhone, txtPhone,
                btnAdd, btnSearch, btnClearForm, txtSearch
            });
            
            this.Controls.AddRange(new Control[] 
            {
                dataGridView, panelInput, statusLabel
            });
            
            // Настройка DataGridView
            ConfigureDataGridView();
            
            // Обработчики событий
            btnAdd.Click += (s, e) =>
            {
                if (string.IsNullOrWhiteSpace(txtName.Text))
                {
                    MessageBox.Show("Введите имя!", "Ошибка", 
                        MessageBoxButtons.OK, MessageBoxIcon.Warning);
                    return;
                }
                
                try
                {
                    int newId = database.AddRecord(txtName.Text, txtEmail.Text, txtPhone.Text);
                    MessageBox.Show($"Запись добавлена! ID: {newId}", "Успех",
                        MessageBoxButtons.OK, MessageBoxIcon.Information);
                    
                    ClearInputFields();
                    LoadRecords();
                    UpdateStatus();
                }
                catch (Exception ex)
                {
                    MessageBox.Show($"Ошибка: {ex.Message}", "Ошибка",
                        MessageBoxButtons.OK, MessageBoxIcon.Error);
                }
            };
            
            btnSearch.Click += (s, e) =>
            {
                if (!string.IsNullOrWhiteSpace(txtSearch.Text))
                {
                    var results = database.SearchByName(txtSearch.Text);
                    DisplayRecords(results);
                    statusLabel.Text = $"Найдено записей: {results.Count}";
                }
                else
                {
                    LoadRecords();
                }
            };
            
            btnClearForm.Click += (s, e) => ClearInputFields();
            
            // Контекстное меню для DataGridView
            var contextMenu = new ContextMenuStrip();
            var updateItem = new ToolStripMenuItem("Редактировать");
            var deleteItem = new ToolStripMenuItem("Удалить");
            var refreshItem = new ToolStripMenuItem("Обновить");
            
            contextMenu.Items.AddRange(new ToolStripItem[] 
            { 
                updateItem, deleteItem, refreshItem 
            });
            
            dataGridView.ContextMenuStrip = contextMenu;
            
            // Обработчики контекстного меню
            updateItem.Click += (s, e) => UpdateSelectedRecord();
            deleteItem.Click += (s, e) => DeleteSelectedRecord();
            refreshItem.Click += (s, e) => LoadRecords();
            
            // Двойной клик по записи
            dataGridView.CellDoubleClick += (s, e) => EditRecord(e.RowIndex);
        }
        
        // Элементы формы
        private DataGridView dataGridView;
        private Label statusLabel;
        
        private void ConfigureDataGridView()
        {
            dataGridView.Columns.Clear();
            
            dataGridView.Columns.Add("Id", "ID");
            dataGridView.Columns.Add("Name", "Имя");
            dataGridView.Columns.Add("Email", "Email");
            dataGridView.Columns.Add("Phone", "Телефон");
            dataGridView.Columns.Add("Date", "Дата регистрации");
            
            // Настройка колонок
            dataGridView.Columns["Id"].Width = 50;
            dataGridView.Columns["Name"].Width = 150;
            dataGridView.Columns["Email"].Width = 150;
            dataGridView.Columns["Phone"].Width = 120;
            dataGridView.Columns["Date"].Width = 150;
        }
        
        private void LoadRecords()
        {
            try
            {
                var records = database.GetAllRecords();
                DisplayRecords(records);
                UpdateStatus();
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Ошибка загрузки данных: {ex.Message}", "Ошибка",
                    MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }
        
        private void DisplayRecords(System.Collections.Generic.List<TextFileDatabase.Record> records)
        {
            dataGridView.Rows.Clear();
            
            foreach (var record in records)
            {
                dataGridView.Rows.Add(
                    record.Id,
                    record.Name,
                    record.Email,
                    record.Phone,
                    record.RegistrationDate.ToString("yyyy-MM-dd HH:mm")
                );
            }
        }
        
        private void UpdateStatus()
        {
            int count = database.GetRecordCount();
            string filePath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "database.txt");
            statusLabel.Text = $"Всего записей: {count} | Файл: {filePath}";
        }
        
        private void ClearInputFields()
        {
            // Найдем текстовые поля на форме
            foreach (Control control in this.Controls)
            {
                if (control is Panel panel)
                {
                    foreach (Control ctrl in panel.Controls)
                    {
                        if (ctrl is TextBox textBox)
                        {
                            textBox.Clear();
                        }
                    }
                }
            }
        }
        
        private void EditRecord(int rowIndex)
        {
            if (rowIndex >= 0 && rowIndex < dataGridView.Rows.Count)
            {
                var id = Convert.ToInt32(dataGridView.Rows[rowIndex].Cells["Id"].Value);
                var record = database.GetRecordById(id);
                
                if (record != null)
                {
                    using (var editForm = new EditRecordForm(record))
                    {
                        if (editForm.ShowDialog() == DialogResult.OK)
                        {
                            database.UpdateRecord(editForm.UpdatedRecord);
                            LoadRecords();
                            MessageBox.Show("Запись обновлена!", "Успех",
                                MessageBoxButtons.OK, MessageBoxIcon.Information);
                        }
                    }
                }
            }
        }
        
        private void UpdateSelectedRecord()
        {
            if (dataGridView.SelectedRows.Count > 0)
            {
                EditRecord(dataGridView.SelectedRows[0].Index);
            }
        }
        
        private void DeleteSelectedRecord()
        {
            if (dataGridView.SelectedRows.Count > 0)
            {
                var result = MessageBox.Show("Удалить выбранную запись?", "Подтверждение",
                    MessageBoxButtons.YesNo, MessageBoxIcon.Question);
                
                if (result == DialogResult.Yes)
                {
                    var id = Convert.ToInt32(dataGridView.SelectedRows[0].Cells["Id"].Value);
                    
                    if (database.DeleteRecord(id))
                    {
                        LoadRecords();
                        MessageBox.Show("Запись удалена!", "Успех",
                            MessageBoxButtons.OK, MessageBoxIcon.Information);
                    }
                }
            }
        }
    }
    
    // Форма для редактирования записи
    public class EditRecordForm : Form
    {
        public TextFileDatabase.Record UpdatedRecord { get; private set; }
        private TextBox txtName, txtEmail, txtPhone;
        
        public EditRecordForm(TextFileDatabase.Record record)
        {
            InitializeForm();
            LoadRecordData(record);
        }
        
        private void InitializeForm()
        {
            this.Text = "Редактирование записи";
            this.Size = new Size(400, 250);
            this.StartPosition = FormStartPosition.CenterParent;
            this.FormBorderStyle = FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            
            // Поля ввода
            var lblName = new Label { Text = "Имя:", Location = new Point(20, 30), Width = 100 };
            txtName = new TextBox { Location = new Point(130, 30), Width = 200 };
            
            var lblEmail = new Label { Text = "Email:", Location = new Point(20, 70), Width = 100 };
            txtEmail = new TextBox { Location = new Point(130, 70), Width = 200 };
            
            var lblPhone = new Label { Text = "Телефон:", Location = new Point(20, 110), Width = 100 };
            txtPhone = new TextBox { Location = new Point(130, 110), Width = 200 };
            
            // Кнопки
            var btnSave = new Button 
            { 
                Text = "Сохранить", 
                Location = new Point(100, 160),
                DialogResult = DialogResult.OK
            };
            
            var btnCancel = new Button 
            { 
                Text = "Отмена", 
                Location = new Point(200, 160),
                DialogResult = DialogResult.Cancel
            };
            
            this.Controls.AddRange(new Control[] 
            {
                lblName, txtName, lblEmail, txtEmail, lblPhone, txtPhone,
                btnSave, btnCancel
            });
            
            this.AcceptButton = btnSave;
            this.CancelButton = btnCancel;
        }
        
        private void LoadRecordData(TextFileDatabase.Record record)
        {
            UpdatedRecord = record;
            txtName.Text = record.Name;
            txtEmail.Text = record.Email;
            txtPhone.Text = record.Phone;
        }
        
        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            if (this.DialogResult == DialogResult.OK)
            {
                UpdatedRecord.Name = txtName.Text;
                UpdatedRecord.Email = txtEmail.Text;
                UpdatedRecord.Phone = txtPhone.Text;
            }
            base.OnFormClosing(e);
        }
    }
}

// В конструктор Form1 добавьте:
private void AddMenu()
{
    var menuStrip = new MenuStrip();
    
    // Меню "Файл"
    var fileMenu = new ToolStripMenuItem("Файл");
    var backupItem = new ToolStripMenuItem("Создать резервную копию");
    var exportItem = new ToolStripMenuItem("Экспорт в CSV");
    var clearItem = new ToolStripMenuItem("Очистить базу данных");
    var exitItem = new ToolStripMenuItem("Выход");
    
    fileMenu.DropDownItems.AddRange(new ToolStripItem[] 
    { 
        backupItem, exportItem, clearItem, exitItem 
    });
    
    // Меню "Справка"
    var helpMenu = new ToolStripMenuItem("Справка");
    var aboutItem = new ToolStripMenuItem("О программе");
    
    helpMenu.DropDownItems.Add(aboutItem);
    
    menuStrip.Items.AddRange(new ToolStripItem[] { fileMenu, helpMenu });
    this.MainMenuStrip = menuStrip;
    this.Controls.Add(menuStrip);
    
    // Обработчики меню
    backupItem.Click += (s, e) =>
    {
        database.CreateBackup();
        MessageBox.Show("Резервная копия создана!", "Информация",
            MessageBoxButtons.OK, MessageBoxIcon.Information);
    };
    
    exportItem.Click += (s, e) =>
    {
        using (var saveDialog = new SaveFileDialog())
        {
            saveDialog.Filter = "CSV файлы (*.csv)|*.csv|Все файлы (*.*)|*.*";
            saveDialog.FilterIndex = 1;
            
            if (saveDialog.ShowDialog() == DialogResult.OK)
            {
                database.ExportToCsv(saveDialog.FileName);
                MessageBox.Show($"Данные экспортированы в: {saveDialog.FileName}", 
                    "Успех", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
        }
    };
    
    clearItem.Click += (s, e) =>
    {
        var result = MessageBox.Show("Очистить всю базу данных? Это действие нельзя отменить!",
            "Подтверждение", MessageBoxButtons.YesNo, MessageBoxIcon.Warning);
        
        if (result == DialogResult.Yes)
        {
            database.ClearDatabase();
            LoadRecords();
            MessageBox.Show("База данных очищена!", "Информация",
                MessageBoxButtons.OK, MessageBoxIcon.Information);
        }
    };
    
    exitItem.Click += (s, e) => Application.Exit();
    
    aboutItem.Click += (s, e) =>
    {
        MessageBox.Show("Текстовая база данных v1.0\nСохранение данных в текстовом файле",
            "О программе", MessageBoxButtons.OK, MessageBoxIcon.Information);
    };
}