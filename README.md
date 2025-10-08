# KnowledgeDesk Desktop Client

A modern desktop file management application built with Python Tkinter and Flask backend.

## 🚀 Features

- 🔐 **User Authentication** - Secure login system
- 📁 **File Management** - Upload, download, and delete files
- 🗑️ **Bulk Operations** - Selective and mass file deletion
- 🔍 **File Filtering** - Filter by file type (.txt, .py, .jpg)
- 📊 **File Sorting** - Sort by name, size, or date
- 🔄 **Real-time Sync** - Automatic file synchronization
- 🧪 **Unit Testing** - Comprehensive test coverage

## 🛠️ Tech Stack

- **Frontend**: Python Tkinter (GUI)
- **Backend**: Flask (REST API)
- **Testing**: Python unittest
- **Storage**: JSON database + file system

## 📦 Installation

1. Clone the repository:
```bash
git clone https://github.com/kkrasnova/knowledge-desk-desktop-client.git
cd knowledge-desk-desktop-client
```

2. Install dependencies:
```bash
pip install -r requirements.txt
pip install -r server_requirements.txt
```

## 🎮 Usage

### Start the Server
```bash
python3 simple_server.py
```
Server will be available at: http://localhost:5001

### Start the Client
```bash
python3 main.py
```

### Login Credentials
- **Username**: `student`
- **Password**: `password`

## 🧪 Testing

Run the unit tests:
```bash
python3 test_knowledge_desk.py
```

Expected output:
```
🎯 Процент успешности: 100.0%
```

## 📁 Project Structure

```
knowledge-desk-desktop-client/
├── main.py                    # Main desktop client
├── simple_server.py           # Flask backend server
├── test_knowledge_desk.py     # Unit tests
├── requirements.txt           # Client dependencies
├── server_requirements.txt    # Server dependencies
├── files_database.json        # File metadata database
├── uploads/                   # File storage directory
└── README.md                  # This file
```

## 🎯 Key Features

### File Operations
- **Upload**: Drag & drop or browse files
- **Download Selected**: Download files with checkboxes
- **Download All**: Download all files at once
- **Delete Selected**: Remove specific files
- **Delete All**: Remove all files (with confirmation)

### User Interface
- **Modern GUI**: Clean Tkinter interface
- **File Preview**: View text and image files
- **Status Bar**: Real-time operation feedback
- **Filtering**: Quick file type filtering
- **Sorting**: Multiple sorting options

## 🔧 API Endpoints

- `POST /api/auth/login` - User authentication
- `GET /api/files` - List all files
- `POST /api/files/upload` - Upload file
- `DELETE /api/files/{filename}` - Delete file
- `GET /api/health` - Server health check

## 📊 Project Status

- ✅ **Core Functionality** - Complete
- ✅ **Unit Tests** - 100% pass rate
- ✅ **GUI Implementation** - Complete
- ✅ **Server Integration** - Complete
- ✅ **File Management** - Complete
- ✅ **Authentication** - Complete

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is part of a university assignment for Information Technologies course.

## 👨‍💻 Author

**Anastasiia Krasnova**
- GitHub: [@kkrasnova](https://github.com/kkrasnova)
- Project: KnowledgeDesk Desktop Client

---

*Built with ❤️ using Python, Tkinter, and Flask*
