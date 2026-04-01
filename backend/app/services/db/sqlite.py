import aiosqlite
import os
from app.services.db.base import DatabaseService

DOMAINS = [
    {
        "name": "WinDbg and x86 Architecture",
        "description": "x86 memory model, CPU registers, WinDbg usage, breakpoints, and memory manipulation.",
        "sort_order": 1,
        "lessons": [
            ("Introduction to x86 Architecture", 1),
            ("Introduction to Windows Debugger", 2),
            ("Accessing and Manipulating Memory from WinDbg", 3),
            ("Controlling Program Execution in WinDbg", 4),
            ("Additional WinDbg Features", 5),
        ]
    },
    {
        "name": "Exploiting Stack Overflows",
        "description": "Classic Win32 stack buffer overflow exploitation without mitigations.",
        "sort_order": 2,
        "lessons": [
            ("Stack Overflows Introduction", 1),
            ("Crashing the Target Application", 2),
            ("Controlling EIP", 3),
            ("Locating Space for Shellcode", 4),
            ("Checking for Bad Characters", 5),
            ("Redirecting Execution Flow", 6),
            ("Finding a Return Address", 7),
            ("Generating and Delivering Shellcode", 8),
        ]
    },
    {
        "name": "Exploiting SEH Overflows",
        "description": "Structured Exception Handler overflows, P/P/R chains, and island-hopping.",
        "sort_order": 3,
        "lessons": [
            ("Introduction to Structured Exception Handling", 1),
            ("SEH Validation and Bypass", 2),
            ("Gaining Code Execution via SEH", 3),
            ("Detecting Bad Characters in SEH Exploits", 4),
            ("Finding a P/P/R Instruction Sequence", 5),
            ("Island-Hopping in Assembly", 6),
        ]
    },
    {
        "name": "Introduction to IDA Pro",
        "description": "Static analysis, IDA Pro UI, search functionality, and WinDbg synchronization.",
        "sort_order": 4,
        "lessons": [
            ("IDA Pro Interface and Basic Functionality", 1),
            ("Search Functionality in IDA Pro", 2),
            ("Static-Dynamic Analysis Synchronization", 3),
            ("Tracing Execution with IDA Pro", 4),
        ]
    },
    {
        "name": "Egghunters",
        "description": "Overcoming space restrictions using egghunters, SEH-based egghunters, and portability.",
        "sort_order": 5,
        "lessons": [
            ("Egghunter Theory and Space Restrictions", 1),
            ("Partial EIP Overwrite Technique", 2),
            ("Windows Heap Memory Manager", 3),
            ("System Calls and Egghunter Implementation", 4),
            ("SEH-Based Egghunter", 5),
            ("Porting Egghunters to Windows 10", 6),
        ]
    },
    {
        "name": "Creating Custom Shellcode",
        "description": "x86 calling conventions, PEB method, symbol resolution, NULL-free PIC shellcode, reverse shell.",
        "sort_order": 6,
        "lessons": [
            ("Calling Conventions on x86", 1),
            ("The System Call Problem", 2),
            ("Finding kernel32.dll via PEB", 3),
            ("Export Directory Table and Symbol Resolution", 4),
            ("NULL-Free Position-Independent Shellcode", 5),
            ("Building a Reverse Shell in Shellcode", 6),
        ]
    },
    {
        "name": "Reverse Engineering for Bugs",
        "description": "Protocol reverse engineering, API hooking, WinDbg/IDA synchronization, bug hunting.",
        "sort_order": 7,
        "lessons": [
            ("Application Enumeration and Recon", 1),
            ("Hooking the recv API", 2),
            ("Synchronizing WinDbg and IDA Pro", 3),
            ("Tracing and Understanding Input Handling", 4),
            ("Reverse Engineering a Custom Protocol", 5),
            ("Exploiting memcpy for EIP Control", 6),
        ]
    },
    {
        "name": "Stack Overflows and DEP Bypass",
        "description": "Data Execution Prevention theory, Return Oriented Programming, gadget selection, VirtualAlloc ROP chain.",
        "sort_order": 8,
        "lessons": [
            ("DEP Theory and Windows Defender Exploit Guard", 1),
            ("Origins and Evolution of ROP", 2),
            ("Gadget Discovery with RP++ and Pykd", 3),
            ("Building a VirtualAlloc ROP Chain", 4),
            ("Patching Arguments and Return Addresses", 5),
            ("Getting a Reverse Shell via ROP", 6),
        ]
    },
    {
        "name": "Stack Overflows and ASLR Bypass",
        "description": "ASLR implementation, information leaks, module base leaking, DEP bypass with WriteProcessMemory.",
        "sort_order": 9,
        "lessons": [
            ("ASLR Theory and Bypass Approaches", 1),
            ("Arbitrary Symbol Resolution Leaks", 2),
            ("Leaking a Module Base Address", 3),
            ("Bad Character Handling in ASLR Exploits", 4),
            ("WriteProcessMemory DEP Bypass", 5),
            ("Handmade ROP Decoder", 6),
            ("Automating Shellcode Encoding", 7),
        ]
    },
    {
        "name": "Format String Attacks Part I",
        "description": "Format string theory, reading from the stack, ASLR bypass via format string leaks.",
        "sort_order": 10,
        "lessons": [
            ("Format String Theory and Exploitation", 1),
            ("Reverse Engineering a Vulnerable Code Path", 2),
            ("Reading the Remote Event Log", 3),
            ("Leaking Stack Addresses Remotely", 4),
            ("Bypassing ASLR with Format Strings", 5),
        ]
    },
    {
        "name": "Format String Attacks Part II",
        "description": "Write primitives, DWORD overwrites, EIP control, stack pivots, and code execution.",
        "sort_order": 11,
        "lessons": [
            ("Write Primitive with Format Strings", 1),
            ("Overcoming Format String Limitations", 2),
            ("Overwriting EIP with Format Strings", 3),
            ("Stack Pivot Techniques", 4),
            ("ROP Limitations and Getting a Shell", 5),
        ]
    },
]


class SQLiteService(DatabaseService):

    def __init__(self):
        self.db_path = os.getenv("DATABASE_URL", "./osed_tutor.db")
        self._conn: aiosqlite.Connection | None = None

    async def connect(self) -> None:
        self._conn = await aiosqlite.connect(self.db_path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA journal_mode=WAL")
        await self._conn.execute("PRAGMA foreign_keys=ON")
        await self._run_migrations()

    async def disconnect(self) -> None:
        if self._conn:
            await self._conn.close()

    async def execute(self, query: str, params: tuple = ()) -> aiosqlite.Cursor:
        cursor = await self._conn.execute(query, params)
        await self._conn.commit()
        return cursor

    async def fetchone(self, query: str, params: tuple = ()) -> dict | None:
        cursor = await self._conn.execute(query, params)
        row = await cursor.fetchone()
        return dict(row) if row else None

    async def fetchall(self, query: str, params: tuple = ()) -> list[dict]:
        cursor = await self._conn.execute(query, params)
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]

    async def _run_migrations(self) -> None:
        await self._conn.executescript("""
            CREATE TABLE IF NOT EXISTS domains (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT NOT NULL UNIQUE,
                description TEXT,
                sort_order  INTEGER DEFAULT 0,
                created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS lessons (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                domain_id        INTEGER NOT NULL REFERENCES domains(id) ON DELETE CASCADE,
                title            TEXT NOT NULL,
                content          TEXT,
                cached_at        DATETIME,
                assignment_type  TEXT,
                assignment_prompt TEXT,
                sort_order       INTEGER DEFAULT 0,
                created_at       DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS lesson_status (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                lesson_id       INTEGER NOT NULL UNIQUE REFERENCES lessons(id) ON DELETE CASCADE,
                status          TEXT NOT NULL DEFAULT 'todo',
                due_at          DATETIME,
                interval_days   REAL DEFAULT 1,
                ease_factor     REAL DEFAULT 2.5,
                review_count    INTEGER DEFAULT 0,
                last_grade      REAL,
                last_confidence INTEGER,
                updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP
            );
                                       
            CREATE TABLE IF NOT EXISTS assignment_submissions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                lesson_id   INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
                answer      TEXT NOT NULL,
                grade       REAL NOT NULL,
                feedback    TEXT,
                gaps        TEXT,
                submitted_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
                                       
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                lesson_id  INTEGER NOT NULL UNIQUE REFERENCES lessons(id) ON DELETE CASCADE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS chat_messages (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
                role       TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content    TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)
        await self._conn.commit()
        await self._seed_domains()

    async def _seed_domains(self) -> None:
        for domain in DOMAINS:
            # Insert domain if it doesn't exist
            existing = await self.fetchone(
                "SELECT id FROM domains WHERE name = ?", (domain["name"],)
            )
            if not existing:
                cursor = await self.execute(
                    "INSERT INTO domains (name, description, sort_order) VALUES (?, ?, ?)",
                    (domain["name"], domain["description"], domain["sort_order"]),
                )
                domain_id = cursor.lastrowid
            else:
                domain_id = existing["id"]

            # Insert lessons if they don't exist
            for title, sort_order in domain["lessons"]:
                exists = await self.fetchone(
                    "SELECT id FROM lessons WHERE domain_id = ? AND title = ?",
                    (domain_id, title),
                )
                if not exists:
                    lesson_cursor = await self.execute(
                        "INSERT INTO lessons (domain_id, title, sort_order) VALUES (?, ?, ?)",
                        (domain_id, title, sort_order),
                    )
                    # Create the lesson_status row immediately
                    await self.execute(
                        "INSERT INTO lesson_status (lesson_id) VALUES (?)",
                        (lesson_cursor.lastrowid,),
                    )