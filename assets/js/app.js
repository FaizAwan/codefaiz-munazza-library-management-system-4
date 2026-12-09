/**
 * Sovereign Books — Core Library Engine, Role Auth & Fine Calculator
 * Stores state cleanly in localStorage so all pages share live updates.
 */

(function (window) {
  'use strict';

  const DB_KEY = 'sovereign_books_db_v3';
  const SESSION_KEY = 'sovereign_books_session_v1';
  const DAILY_FINE_RATE = 2.00; // $2.00 per overdue day

  const AVAILABLE_COVER_IMAGES = [
    { label: 'Whispers in the Rosewood (Clothbound)', path: 'assets/images/book-rosewood.jpg' },
    { label: 'Astronomy & Astrophysics (Clothbound)', path: 'assets/images/book-astronomy.jpg' },
    { label: 'Algorithms (Clothbound)', path: 'assets/images/book-algorithms.jpg' },
    { label: 'The Whispering Fern (Clothbound)', path: 'assets/images/book-fern.jpg' },
    { label: 'Structural Essence (Clothbound)', path: 'assets/images/book-architecture.jpg' },
    { label: 'Behavioral Psychology (Clothbound)', path: 'assets/images/book-psychology.jpg' },
    { label: 'Harry Potter and the Sorcerer\'s Stone', path: 'assets/images/book-harry-potter.jpg' },
    { label: 'Trust Fall', path: 'assets/images/book-trust-fall.jpg' },
    { label: 'Fearless', path: 'assets/images/book-fearless.jpg' },
    { label: 'Saving 6', path: 'assets/images/book-saving-6.jpg' },
    { label: 'A Walk in the Park', path: 'assets/images/book-walk-park.jpg' },
    { label: 'A Marriage at Sea', path: 'assets/images/book-marriage-sea.jpg' },
    { label: 'How to Win at Travel', path: 'assets/images/book-win-travel.jpg' },
    { label: 'Let\'s Make Bread!', path: 'assets/images/book-make-bread.jpg' },
    { label: 'Tasty: A History of Yummy Experiments', path: 'assets/images/book-tasty.jpg' },
    { label: 'World Kitchen', path: 'assets/images/book-world-kitchen.jpg' },
    { label: 'Moving to Mars', path: 'assets/images/book-moving-mars.jpg' },
    { label: 'Science Comics: Human Spaceflight', path: 'assets/images/book-human-spaceflight.jpg' },
    { label: 'Red Queen', path: 'assets/images/book-red-queen.png' },
    { label: '1984 (Royal Edition)', path: 'assets/images/book-1984.jpg' },
    { label: 'The Power of Habit (Royal Edition)', path: 'assets/images/book-habit.jpg' },
    { label: 'Thinking, Fast and Slow (Royal Edition)', path: 'assets/images/book-thinking.jpg' },
    { label: 'Cosmos (Royal Edition)', path: 'assets/images/book-cosmos.jpg' },
    { label: 'Royal Botanical Atlas', path: 'assets/images/book-botany.jpg' },
    { label: 'Towards a New Architecture', path: 'assets/images/book-new-arch.jpg' }
  ];

  // --------------------------------------------------------------------------
  // Date Helpers (Timezone-safe local YYYY-MM-DD)
  // --------------------------------------------------------------------------
  function toYMD(dateObj) {
    const y = dateObj.getFullYear();
    const m = String(dateObj.getMonth() + 1).padStart(2, '0');
    const d = String(dateObj.getDate()).padStart(2, '0');
    return `${y}-${m}-${d}`;
  }

  function todayYMD() {
    return toYMD(new Date());
  }

  function addDaysYMD(ymd, days) {
    const dt = parseLocalDate(ymd);
    dt.setDate(dt.getDate() + days);
    return toYMD(dt);
  }

  function parseLocalDate(ymd) {
    if (!ymd) return new Date();
    const parts = String(ymd).split('-').map(Number);
    return new Date(parts[0], (parts[1] || 1) - 1, parts[2] || 1);
  }

  function formatDisplayDate(ymd) {
    if (!ymd) return '—';
    const dt = parseLocalDate(ymd);
    return dt.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
  }

  function formatCurrency(amount) {
    const num = Number(amount || 0);
    return '$' + num.toFixed(2);
  }

  // --------------------------------------------------------------------------
  // Seed Database
  // --------------------------------------------------------------------------
  function buildSeedData() {
    const today = todayYMD();
    return {
      librarians: [
        {
          id: 'LIB-01',
          name: 'Lady Victoria Ashford',
          email: 'librarian@sovereignbooks.org',
          password: 'royal2026',
          title: 'Chief Royal Librarian'
        }
      ],
      members: [
        {
          id: 'M-1001',
          name: 'Eleanor Hart',
          email: 'eleanor.hart@member.org',
          password: 'member123',
          phone: '+1 (555) 210-4412',
          tier: 'Sovereign Patron',
          joinedDate: addDaysYMD(today, -180),
          status: 'active'
        },
        {
          id: 'M-1002',
          name: 'Arthur Pendelton',
          email: 'arthur.pendelton@member.org',
          password: 'member123',
          phone: '+1 (555) 392-8810',
          tier: 'Royal Fellow',
          joinedDate: addDaysYMD(today, -120),
          status: 'active'
        },
        {
          id: 'M-1003',
          name: 'Clara Beaumont',
          email: 'clara.beaumont@member.org',
          password: 'member123',
          phone: '+1 (555) 674-1920',
          tier: 'Civic Reader',
          joinedDate: addDaysYMD(today, -64),
          status: 'active'
        },
        {
          id: 'M-1004',
          name: 'Julian Vance',
          email: 'julian.vance@member.org',
          password: 'member123',
          phone: '+1 (555) 812-3045',
          tier: 'Sovereign Patron',
          joinedDate: addDaysYMD(today, -95),
          status: 'active'
        }
      ],
      books: [
        {
          id: 'B-101',
          title: 'Whispers in the Rosewood',
          author: 'Eleanor Vance',
          category: 'Literature',
          year: 1898,
          isbn: '9780141036144',
          shelf: 'LIT-B09',
          totalCopies: 6,
          availableCopies: 5,
          image: 'assets/images/book-rosewood.jpg',
          description: 'Gilded rose-clothbound collector edition preserved in the Royal Pavilion wing.'
        },
        {
          id: 'B-102',
          title: 'Astronomy & Astrophysics',
          author: 'Prof. Eleanor Vance',
          category: 'Science',
          year: 2024,
          isbn: '9780393354324',
          shelf: 'SCI-D11',
          totalCopies: 5,
          availableCopies: 4,
          image: 'assets/images/book-astronomy.jpg',
          description: 'Principles and discoveries of celestial mechanics with gold-foil orbital plates.'
        },
        {
          id: 'B-103',
          title: 'Algorithms: Introduction to Computing',
          author: 'Robert Sedgewick & Kevin Wayne',
          category: 'Computer Science',
          year: 2022,
          isbn: '9780262033848',
          shelf: 'CS-A12',
          totalCopies: 4,
          availableCopies: 3,
          image: 'assets/images/book-algorithms.jpg',
          description: 'Royal sapphire clothbound compendium of graph theory, sorting, and computing.'
        },
        {
          id: 'B-104',
          title: 'The Whispering Fern',
          author: 'Eleanor Vance',
          category: 'Literature',
          year: 2023,
          isbn: '9780143127550',
          shelf: 'LIT-B04',
          totalCopies: 3,
          availableCopies: 2,
          image: 'assets/images/book-fern.jpg',
          description: 'Aster Press botanical novel bound in blush linen with gilded fern foil.'
        },
        {
          id: 'B-105',
          title: 'Structural Essence: Architecture of Form',
          author: 'Arch Press Monograph',
          category: 'Architecture & Urbanism',
          year: 2021,
          isbn: '9780300251210',
          shelf: 'ARC-C02',
          totalCopies: 3,
          availableCopies: 3,
          image: 'assets/images/book-architecture.jpg',
          description: 'Modernist architectural monograph exploring civic reading halls and proportion.'
        },
        {
          id: 'B-106',
          title: 'Behavioral Psychology & Human Decisions',
          author: 'Dr. Isabelle Chen',
          category: 'Psychology',
          year: 2024,
          isbn: '9780812981605',
          shelf: 'PSY-E03',
          totalCopies: 4,
          availableCopies: 4,
          image: 'assets/images/book-psychology.jpg',
          description: 'A modern synthesis of economics, cognition, and human judgment.'
        },
        {
          id: 'B-107',
          title: 'Harry Potter and the Sorcerer\'s Stone',
          author: 'J. K. Rowling',
          category: 'Fantasy & Fiction',
          year: 1998,
          isbn: '9780590353427',
          shelf: 'FAN-A01',
          totalCopies: 6,
          availableCopies: 6,
          image: 'assets/images/book-harry-potter.jpg',
          description: 'Collector illustrated edition of the timeless wizarding classic.'
        },
        {
          id: 'B-108',
          title: 'Trust Fall',
          author: 'Lynn Painter',
          category: 'Contemporary Fiction',
          year: 2024,
          isbn: '9781665947213',
          shelf: 'FIC-C04',
          totalCopies: 4,
          availableCopies: 4,
          image: 'assets/images/book-trust-fall.jpg',
          description: 'Bright contemporary New York story by #1 New York Times bestselling author.'
        },
        {
          id: 'B-109',
          title: 'Fearless',
          author: 'Lauren Roberts',
          category: 'Fantasy & Fiction',
          year: 2025,
          isbn: '9781665955447',
          shelf: 'FAN-A07',
          totalCopies: 5,
          availableCopies: 5,
          image: 'assets/images/book-fearless.jpg',
          description: 'Crown-and-rose edition from the Powerless royal fantasy trilogy.'
        },
        {
          id: 'B-110',
          title: 'Saving 6 (Boys of Tommen #3)',
          author: 'Chloe Walsh',
          category: 'Contemporary Fiction',
          year: 2023,
          isbn: '9781728290980',
          shelf: 'FIC-C09',
          totalCopies: 4,
          availableCopies: 4,
          image: 'assets/images/book-saving-6.jpg',
          description: 'New York Times bestselling contemporary drama edition.'
        },
        {
          id: 'B-111',
          title: 'A Walk in the Park',
          author: 'Kevin Fedarko',
          category: 'Travel & Adventure',
          year: 2024,
          isbn: '9781501183058',
          shelf: 'TRV-E02',
          totalCopies: 4,
          availableCopies: 4,
          image: 'assets/images/book-walk-park.jpg',
          description: 'The true story of a spectacular expedition across the Grand Canyon.'
        },
        {
          id: 'B-112',
          title: 'A Marriage at Sea',
          author: 'Sophie Elmhirst',
          category: 'Travel & Adventure',
          year: 2025,
          isbn: '9780593731048',
          shelf: 'TRV-E05',
          totalCopies: 3,
          availableCopies: 3,
          image: 'assets/images/book-marriage-sea.jpg',
          description: 'A true story of love, obsession, and survival on the open ocean.'
        },
        {
          id: 'B-113',
          title: 'How to Win at Travel',
          author: 'Brian Kelly',
          category: 'Travel & Adventure',
          year: 2025,
          isbn: '9781668049211',
          shelf: 'TRV-E08',
          totalCopies: 5,
          availableCopies: 5,
          image: 'assets/images/book-win-travel.jpg',
          description: 'Essential field guide by the founder of The Points Guy.'
        },
        {
          id: 'B-114',
          title: 'Let\'s Make Bread! A Comic Book Cookbook',
          author: 'Ken Forkish & Sarah Becan',
          category: 'Culinary Arts',
          year: 2024,
          isbn: '9781984860491',
          shelf: 'CUL-F01',
          totalCopies: 4,
          availableCopies: 4,
          image: 'assets/images/book-make-bread.jpg',
          description: 'Illustrated artisan breadmaking guide with step-by-step comic panels.'
        },
        {
          id: 'B-115',
          title: 'Tasty: A History of Yummy Experiments',
          author: 'Victoria Grace Elliott',
          category: 'Culinary Arts',
          year: 2023,
          isbn: '9780593488997',
          shelf: 'CUL-F04',
          totalCopies: 4,
          availableCopies: 4,
          image: 'assets/images/book-tasty.jpg',
          description: 'Playful illustrated chronicle of culinary inventions and food history.'
        },
        {
          id: 'B-116',
          title: 'World Kitchen: Family Recipes',
          author: 'Abigail Wheatley',
          category: 'Culinary Arts',
          year: 2024,
          isbn: '9781805071204',
          shelf: 'CUL-F07',
          totalCopies: 3,
          availableCopies: 3,
          image: 'assets/images/book-world-kitchen.jpg',
          description: 'Usborne illustrated anthology of traditional family dishes around the world.'
        },
        {
          id: 'B-117',
          title: 'Moving to Mars',
          author: 'Eduard Altarriba',
          category: 'Science',
          year: 2023,
          isbn: '9781915588043',
          shelf: 'SCI-D04',
          totalCopies: 4,
          availableCopies: 4,
          image: 'assets/images/book-moving-mars.jpg',
          description: 'Illustrated engineering guide to building a colony on the Red Planet.'
        },
        {
          id: 'B-118',
          title: 'Science Comics: Human Spaceflight',
          author: 'Andy Hirsch',
          category: 'Science',
          year: 2024,
          isbn: '9781250853196',
          shelf: 'SCI-D09',
          totalCopies: 5,
          availableCopies: 5,
          image: 'assets/images/book-human-spaceflight.jpg',
          description: 'Rockets, orbital rivalry, and the story of human space exploration.'
        },
        {
          id: 'B-119',
          title: 'Red Queen',
          author: 'Victoria Aveyard',
          category: 'Fantasy & Fiction',
          year: 2015,
          isbn: '9780062310637',
          shelf: 'FAN-A12',
          totalCopies: 5,
          availableCopies: 5,
          image: 'assets/images/book-red-queen.png',
          description: 'Silver-and-scarlet royal crown fantasy edition.'
        },
        {
          id: 'B-120',
          title: '1984 (Royal Clothbound Edition)',
          author: 'George Orwell',
          category: 'Literature',
          year: 2008,
          isbn: '9780141036149',
          shelf: 'LIT-B10',
          totalCopies: 6,
          availableCopies: 6,
          image: 'assets/images/book-1984.jpg',
          description: 'Crimson and navy gilded royal edition of the classic dystopian masterwork.'
        },
        {
          id: 'B-121',
          title: 'Thinking, Fast and Slow',
          author: 'Daniel Kahneman',
          category: 'Psychology',
          year: 2013,
          isbn: '9780374533557',
          shelf: 'PSY-E05',
          totalCopies: 5,
          availableCopies: 5,
          image: 'assets/images/book-thinking.jpg',
          description: 'Landmark study of dual-system judgment and rational decision making.'
        },
        {
          id: 'B-122',
          title: 'The Power of Habit',
          author: 'Charles Duhigg',
          category: 'Psychology',
          year: 2014,
          isbn: '9780812981609',
          shelf: 'PSY-E07',
          totalCopies: 3,
          availableCopies: 3,
          image: 'assets/images/book-habit.jpg',
          description: 'Why habits form in civic life and how deliberate routines reshape outcomes.'
        },
        {
          id: 'B-123',
          title: 'Cosmos',
          author: 'Carl Sagan',
          category: 'Science',
          year: 2013,
          isbn: '9780345539434',
          shelf: 'SCI-D07',
          totalCopies: 5,
          availableCopies: 5,
          image: 'assets/images/book-cosmos.jpg',
          description: 'Illustrated chronicle of fifteen billion years of cosmic evolution.'
        },
        {
          id: 'B-124',
          title: 'Royal Botanical Atlas',
          author: 'Clara Whitfield',
          category: 'Fine Arts',
          year: 2020,
          isbn: '9780500519424',
          shelf: 'ART-F02',
          totalCopies: 3,
          availableCopies: 3,
          image: 'assets/images/book-botany.jpg',
          description: 'Pressed-flora illustrations and gilded botanical plates on cotton paper.'
        },
        {
          id: 'B-125',
          title: 'Towards a New Architecture',
          author: 'Le Corbusier',
          category: 'Architecture & Urbanism',
          year: 1986,
          isbn: '9780486250236',
          shelf: 'ARC-C08',
          totalCopies: 3,
          availableCopies: 3,
          image: 'assets/images/book-new-arch.jpg',
          description: 'Classic manifesto on daylight, proportion, and structural clarity.'
        }
      ],
      loans: [
        {
          id: 'L-2001',
          bookId: 'B-101',
          memberId: 'M-1001',
          issueDate: addDaysYMD(today, -19),
          dueDate: addDaysYMD(today, -5),
          returnDate: null,
          status: 'issued',
          daysLate: 0,
          fineAmount: 0,
          notes: 'Collector folio checkout — overdue by 5 days'
        },
        {
          id: 'L-2002',
          bookId: 'B-104',
          memberId: 'M-1001',
          issueDate: addDaysYMD(today, -3),
          dueDate: addDaysYMD(today, 11),
          returnDate: null,
          status: 'issued',
          daysLate: 0,
          fineAmount: 0,
          notes: 'Standard 14-day civic loan'
        },
        {
          id: 'L-2003',
          bookId: 'B-102',
          memberId: 'M-1002',
          issueDate: addDaysYMD(today, -18),
          dueDate: addDaysYMD(today, -4),
          returnDate: null,
          status: 'issued',
          daysLate: 0,
          fineAmount: 0,
          notes: 'Observatory reference loan — overdue'
        },
        {
          id: 'L-2004',
          bookId: 'B-103',
          memberId: 'M-1003',
          issueDate: addDaysYMD(today, -2),
          dueDate: addDaysYMD(today, 12),
          returnDate: null,
          status: 'issued',
          daysLate: 0,
          fineAmount: 0,
          notes: 'Course study copy'
        },
        {
          id: 'L-2005',
          bookId: 'B-106',
          memberId: 'M-1004',
          issueDate: addDaysYMD(today, -20),
          dueDate: addDaysYMD(today, -6),
          returnDate: addDaysYMD(today, -3),
          status: 'returned',
          daysLate: 3,
          fineAmount: 6.00,
          notes: 'Returned 3 days past due date'
        }
      ],
      fines: [
        {
          id: 'F-3001',
          loanId: 'L-2005',
          memberId: 'M-1004',
          bookId: 'B-106',
          daysLate: 3,
          dailyRate: DAILY_FINE_RATE,
          amount: 6.00,
          status: 'unpaid',
          createdAt: addDaysYMD(today, -3),
          paidAt: null,
          notes: 'Late return fee (3 days @ $2.00/day)'
        },
        {
          id: 'F-3002',
          loanId: 'L-1998',
          memberId: 'M-1001',
          bookId: 'B-102',
          daysLate: 2,
          dailyRate: DAILY_FINE_RATE,
          amount: 4.00,
          status: 'paid',
          createdAt: addDaysYMD(today, -25),
          paidAt: addDaysYMD(today, -22),
          notes: 'Settled at Royal Desk'
        }
      ]
    };
  }

  function isPythonBackend() {
    return !!(window.__SOVEREIGN_STATE__ && window.__SOVEREIGN_STATE__.pythonBackend);
  }

  function syncRequest(method, url, payload) {
    const xhr = new XMLHttpRequest();
    xhr.open(method, url, false);
    if (payload !== undefined) {
      xhr.setRequestHeader('Content-Type', 'application/json');
      xhr.send(JSON.stringify(payload || {}));
    } else {
      xhr.send();
    }
    try {
      return JSON.parse(xhr.responseText || '{}');
    } catch (e) {
      return { ok: false, error: 'Server communication error.' };
    }
  }

  function syncPost(url, payload) {
    return syncRequest('POST', url, payload);
  }

  function getDB() {
    if (isPythonBackend()) {
      return window.__SOVEREIGN_STATE__.db;
    }
    try {
      const raw = localStorage.getItem(DB_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && Array.isArray(parsed.books) && Array.isArray(parsed.members)) {
          return parsed;
        }
      }
    } catch (e) {
      // Fallback to seed
    }
    const seed = buildSeedData();
    saveDB(seed);
    return seed;
  }

  function saveDB(db) {
    if (isPythonBackend()) {
      const res = syncPost('/api/db/save', db);
      if (res && res.ok && res.db) {
        window.__SOVEREIGN_STATE__.db = res.db;
      } else {
        window.__SOVEREIGN_STATE__.db = db;
      }
      return;
    }
    localStorage.setItem(DB_KEY, JSON.stringify(db));
  }

  function resetDB() {
    if (isPythonBackend()) {
      const res = syncPost('/api/db/reset', {});
      if (res && res.ok && res.db) {
        window.__SOVEREIGN_STATE__.db = res.db;
        return res.db;
      }
      return window.__SOVEREIGN_STATE__.db;
    }
    const seed = buildSeedData();
    saveDB(seed);
    return seed;
  }

  function generateId(prefix, list) {
    let maxNum = 1000;
    (list || []).forEach(item => {
      const match = String(item.id || '').match(/(\d+)$/);
      if (match) {
        const n = parseInt(match[1], 10);
        if (n > maxNum) maxNum = n;
      }
    });
    return `${prefix}-${maxNum + 1}`;
  }

  // --------------------------------------------------------------------------
  // Authentication & Role Isolation
  // --------------------------------------------------------------------------
  function getSession() {
    if (isPythonBackend()) {
      return window.__SOVEREIGN_STATE__.session || null;
    }
    try {
      const raw = localStorage.getItem(SESSION_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch (e) {
      return null;
    }
  }

  function login(role, email, password) {
    if (isPythonBackend()) {
      const res = syncPost('/api/auth/login', { role, email, password });
      if (res && res.ok) {
        window.__SOVEREIGN_STATE__.session = res.session;
        if (res.db) window.__SOVEREIGN_STATE__.db = res.db;
        return { ok: true, session: res.session };
      }
      return { ok: false, error: (res && res.error) || 'Invalid credentials.' };
    }
    const db = getDB();
    const cleanEmail = String(email || '').trim().toLowerCase();
    const cleanPass = String(password || '');

    if (role === 'librarian') {
      const lib = db.librarians.find(
        l => l.email.toLowerCase() === cleanEmail && l.password === cleanPass
      );
      if (!lib) return { ok: false, error: 'Invalid Librarian email or password.' };
      const session = {
        role: 'librarian',
        userId: lib.id,
        name: lib.name,
        email: lib.email,
        subtitle: lib.title
      };
      localStorage.setItem(SESSION_KEY, JSON.stringify(session));
      return { ok: true, session };
    }

    if (role === 'member') {
      const member = db.members.find(
        m => m.email.toLowerCase() === cleanEmail && m.password === cleanPass
      );
      if (!member) return { ok: false, error: 'Invalid Member email or password.' };
      if (member.status === 'suspended') {
        return { ok: false, error: 'This membership is currently suspended. Please contact the Librarian.' };
      }
      const session = {
        role: 'member',
        userId: member.id,
        name: member.name,
        email: member.email,
        subtitle: member.tier
      };
      localStorage.setItem(SESSION_KEY, JSON.stringify(session));
      return { ok: true, session };
    }

    return { ok: false, error: 'Please select a valid portal role.' };
  }

  function logout() {
    if (isPythonBackend()) {
      syncPost('/api/auth/logout', {});
      window.__SOVEREIGN_STATE__.session = null;
      window.location.href = 'login.html';
      return;
    }
    localStorage.removeItem(SESSION_KEY);
    window.location.href = 'login.html';
  }

  /**
   * Enforces role-based screen isolation.
   * Returns session if authorized, or renders access-guard / redirects and returns null.
   */
  function requireAuth(allowedRoles) {
    const session = getSession();
    if (!session) {
      window.location.href = 'login.html';
      return null;
    }
    if (Array.isArray(allowedRoles) && !allowedRoles.includes(session.role)) {
      renderHeader('');
      const main = document.querySelector('main');
      if (main) {
        main.innerHTML = `
          <div class="panel fade-in-up" style="max-width:560px;margin:3rem auto;text-align:center;padding:2.5rem;">
            <div class="eyebrow">Restricted Sanctuary</div>
            <h1 class="page-title" style="margin-bottom:0.75rem;">Librarian Access Only</h1>
            <p class="page-subtitle" style="margin-bottom:1.5rem;">
              You are signed in as a <strong>Member</strong> (${escapeHtml(session.name)}).
              Member accounts only have access to their own reading dashboard, catalogue, loans, returns, and fines.
            </p>
            <a href="dashboard.html" class="btn btn-primary">Return to My Member Dashboard</a>
          </div>
        `;
      }
      return null;
    }
    return session;
  }

  // --------------------------------------------------------------------------
  // Fine & Circulation Logic
  // --------------------------------------------------------------------------
  function calculateFineDetails(dueDateStr, returnDateStr) {
    const due = parseLocalDate(dueDateStr);
    const ret = parseLocalDate(returnDateStr || todayYMD());
    const diffMs = ret.getTime() - due.getTime();
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));
    const daysLate = Math.max(0, diffDays);
    const amount = Number((daysLate * DAILY_FINE_RATE).toFixed(2));
    return {
      daysLate,
      dailyRate: DAILY_FINE_RATE,
      amount,
      isLate: daysLate > 0
    };
  }

  function issueBook({ bookId, memberId, issueDate, dueDate, notes }) {
    if (isPythonBackend()) {
      const res = syncPost('/api/loans/issue', { bookId, memberId, issueDate, dueDate, notes });
      if (res && res.ok && res.db) {
        window.__SOVEREIGN_STATE__.db = res.db;
      }
      return res;
    }
    const db = getDB();
    const book = db.books.find(b => b.id === bookId);
    const member = db.members.find(m => m.id === memberId);

    if (!book) return { ok: false, error: 'Selected book not found.' };
    if (!member) return { ok: false, error: 'Selected member not found.' };
    if (book.availableCopies <= 0) {
      return { ok: false, error: `"${book.title}" has no available copies left on the shelf.` };
    }
    if (parseLocalDate(dueDate) < parseLocalDate(issueDate)) {
      return { ok: false, error: 'Due date cannot be earlier than the issue date.' };
    }

    const loan = {
      id: generateId('L', db.loans),
      bookId: book.id,
      memberId: member.id,
      issueDate: issueDate || todayYMD(),
      dueDate: dueDate || addDaysYMD(todayYMD(), 14),
      returnDate: null,
      status: 'issued',
      daysLate: 0,
      fineAmount: 0,
      notes: (notes || '').trim()
    };

    book.availableCopies = Math.max(0, book.availableCopies - 1);
    db.loans.unshift(loan);
    saveDB(db);
    return { ok: true, loan, book, member };
  }

  function returnBook({ loanId, returnDate, notes }) {
    if (isPythonBackend()) {
      const res = syncPost('/api/loans/return', { loanId, returnDate, notes });
      if (res && res.ok && res.db) {
        window.__SOVEREIGN_STATE__.db = res.db;
      }
      return res;
    }
    const db = getDB();
    const loan = db.loans.find(l => l.id === loanId);
    if (!loan) return { ok: false, error: 'Loan record not found.' };
    if (loan.status === 'returned') {
      return { ok: false, error: 'This book has already been returned.' };
    }

    const effectiveReturnDate = returnDate || todayYMD();
    if (parseLocalDate(effectiveReturnDate) < parseLocalDate(loan.issueDate)) {
      return { ok: false, error: 'Return date cannot be earlier than the issue date.' };
    }

    const fineInfo = calculateFineDetails(loan.dueDate, effectiveReturnDate);
    loan.returnDate = effectiveReturnDate;
    loan.status = 'returned';
    loan.daysLate = fineInfo.daysLate;
    loan.fineAmount = fineInfo.amount;
    if (notes && notes.trim()) {
      loan.notes = notes.trim();
    }

    const book = db.books.find(b => b.id === loan.bookId);
    if (book) {
      book.availableCopies = Math.min(book.totalCopies, book.availableCopies + 1);
    }

    let createdFine = null;
    if (fineInfo.amount > 0) {
      createdFine = {
        id: generateId('F', db.fines),
        loanId: loan.id,
        memberId: loan.memberId,
        bookId: loan.bookId,
        daysLate: fineInfo.daysLate,
        dailyRate: fineInfo.dailyRate,
        amount: fineInfo.amount,
        status: 'unpaid',
        createdAt: effectiveReturnDate,
        paidAt: null,
        notes: `Late return fee (${fineInfo.daysLate} day${fineInfo.daysLate === 1 ? '' : 's'} @ ${formatCurrency(fineInfo.dailyRate)}/day)`
      };
      db.fines.unshift(createdFine);
    }

    saveDB(db);
    return { ok: true, loan, fineInfo, createdFine, book };
  }

  // --------------------------------------------------------------------------
  // Shared UI: Header, Footer, Escape HTML, Toasts, Printable Header
  // --------------------------------------------------------------------------
  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function renderHeader(activeKey, options) {
    const opts = options || {};
    const header = document.getElementById('siteHeader');
    if (!header) return;

    const session = getSession();
    const isPublicLanding = !!opts.publicMode;

    let navHtml = '';
    let actionsHtml = '';

    if (isPublicLanding) {
      navHtml = `
        <a class="nav-link" href="#collection">Catalogue</a>
        <a class="nav-link" href="#services">Services</a>
        <a class="nav-link" href="#policies">Policies</a>
        <a class="nav-link" href="#hours">Hours</a>
      `;
      if (session) {
        actionsHtml = `
          <a href="profile.html" class="role-pill ${session.role}" title="View Profile &amp; Activity">
            ${session.role === 'librarian' ? 'Librarian' : 'Member'}: ${escapeHtml(session.name.split(' ')[0])}
          </a>
          <a href="dashboard.html" class="btn btn-primary btn-sm">Open Portal</a>
        `;
      } else {
        actionsHtml = `
          <a href="register.html" class="btn btn-outline btn-sm">Register</a>
          <a href="login.html" class="btn btn-primary">Sign In</a>
        `;
      }
    } else if (session && session.role === 'librarian') {
      const links = [
        { key: 'dashboard', label: 'Dashboard', href: 'dashboard.html' },
        { key: 'books', label: 'Books', href: 'books.html' },
        { key: 'members', label: 'Members', href: 'members.html' },
        { key: 'issue', label: 'Issue', href: 'issue.html' },
        { key: 'return', label: 'Return', href: 'return.html' },
        { key: 'fines', label: 'Fines', href: 'fines.html' },
        { key: 'reservations', label: 'Holds', href: 'reservations.html' },
        { key: 'reports', label: 'Reports', href: 'reports.html' }
      ];
      navHtml = links.map(l =>
        `<a class="nav-link ${activeKey === l.key ? 'active' : ''}" href="${l.href}">${l.label}</a>`
      ).join('');
      actionsHtml = `
        <a href="profile.html" class="role-pill librarian" title="Profile &amp; SQLite Audit Log (${escapeHtml(session.email)})">
          &#9813; ${escapeHtml(session.name)}
        </a>
        <button type="button" class="btn btn-outline btn-sm" id="btnSignOut">Sign Out</button>
      `;
    } else if (session && session.role === 'member') {
      const links = [
        { key: 'dashboard', label: 'My Dashboard', href: 'dashboard.html' },
        { key: 'books', label: 'Catalogue', href: 'books.html' },
        { key: 'issue', label: 'Borrow Book', href: 'issue.html' },
        { key: 'return', label: 'My Returns', href: 'return.html' },
        { key: 'fines', label: 'My Fines', href: 'fines.html' },
        { key: 'reservations', label: 'My Holds', href: 'reservations.html' },
        { key: 'reports', label: 'My Stats', href: 'reports.html' }
      ];
      navHtml = links.map(l =>
        `<a class="nav-link ${activeKey === l.key ? 'active' : ''}" href="${l.href}">${l.label}</a>`
      ).join('');
      actionsHtml = `
        <a href="profile.html" class="role-pill member" title="My Profile &amp; Activity (${escapeHtml(session.email)})">
          ${escapeHtml(session.name)}
        </a>
        <button type="button" class="btn btn-outline btn-sm" id="btnSignOut">Sign Out</button>
      `;
    } else {
      navHtml = `
        <a class="nav-link" href="index.html">Main Page</a>
        <a class="nav-link ${activeKey === 'login' ? 'active' : ''}" href="login.html">Sign In</a>
        <a class="nav-link ${activeKey === 'register' ? 'active' : ''}" href="register.html">Register</a>
      `;
      actionsHtml = `<a href="index.html" class="btn btn-outline btn-sm">Explore Collection</a>`;
    }

    header.className = 'site-header';
    header.innerHTML = `
      <div class="header-inner">
        <a href="index.html" class="brand">
          <img src="assets/images/logo-sovereign.svg" alt="Sovereign Books Logo">
          <span>
            Sovereign Books
            <span class="brand-subtitle">Royal Pavilion Library</span>
          </span>
        </a>
        <nav class="nav-links" aria-label="Primary Navigation">
          ${navHtml}
        </nav>
        <div class="header-actions">
          ${actionsHtml}
        </div>
      </div>
    `;

    const signOutBtn = document.getElementById('btnSignOut');
    if (signOutBtn) {
      signOutBtn.addEventListener('click', logout);
    }

    window.addEventListener('scroll', () => {
      header.classList.toggle('scrolled', window.scrollY > 10);
    }, { passive: true });
  }

  function renderFooter() {
    const footer = document.getElementById('siteFooter');
    if (!footer) return;
    footer.className = 'site-footer no-print';
    footer.innerHTML = `
      <div style="max-width:1240px;margin:0 auto;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:1rem;">
        <div style="display:inline-flex;align-items:center;gap:0.6rem;">
          <img src="assets/images/logo-sovereign.svg" alt="Sovereign Books" style="width:28px;height:28px;border-radius:7px;">
          <strong style="font-family:var(--font-serif);color:var(--royal-ink);">Sovereign Books</strong>
          <span>&mdash; Royal Pavilion Reading Room &amp; Civic Collection</span>
        </div>
        <div>Late Return Policy: ${formatCurrency(DAILY_FINE_RATE)}/day &bull; Standard Loan: 14 Days</div>
      </div>
    `;

    if (!document.getElementById('scrollTopBtn')) {
      const btn = document.createElement('button');
      btn.id = 'scrollTopBtn';
      btn.type = 'button';
      btn.className = 'scroll-top-btn no-print';
      btn.title = 'Back to top';
      btn.innerHTML = '&uarr;';
      btn.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });
      document.body.appendChild(btn);
      window.addEventListener('scroll', () => {
        btn.classList.toggle('visible', window.scrollY > 340);
      }, { passive: true });
    }
  }

  function showToast(message, type) {
    let container = document.getElementById('toastContainer');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toastContainer';
      container.className = 'toast-container no-print';
      document.body.appendChild(container);
    }
    const toast = document.createElement('div');
    toast.className = `toast ${type || 'success'}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(8px)';
      toast.style.transition = 'all 0.25s ease';
      setTimeout(() => toast.remove(), 260);
    }, 3400);
  }

  function triggerPrintReport(reportTitle, subtitle) {
    let banner = document.getElementById('printBanner');
    if (!banner) {
      banner = document.createElement('div');
      banner.id = 'printBanner';
      banner.className = 'print-only';
      const main = document.querySelector('main') || document.body;
      main.prepend(banner);
    }
    const session = getSession();
    const nowStr = new Date().toLocaleString('en-US', {
      year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit'
    });
    banner.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #1E3A8A;padding-bottom:12px;margin-bottom:18px;">
        <div style="display:flex;align-items:center;gap:12px;">
          <img src="assets/images/logo-sovereign.svg" alt="Sovereign Books" style="width:44px;height:44px;">
          <div>
            <div style="font-family:Georgia,serif;font-size:20px;font-weight:700;color:#0F172A;">Sovereign Books — ${escapeHtml(reportTitle || 'Official Library Report')}</div>
            <div style="font-size:12px;color:#475569;">${escapeHtml(subtitle || 'Royal Pavilion Reading Room & Civic Collection')}</div>
          </div>
        </div>
        <div style="text-align:right;font-size:11px;color:#475569;">
          <div>Generated: ${escapeHtml(nowStr)}</div>
          <div>Prepared for: ${escapeHtml(session ? `${session.name} (${session.role})` : 'Public Ledger')}</div>
        </div>
      </div>
    `;
    window.print();
  }

  function registerMember(payload) {
    if (isPythonBackend()) {
      const res = syncPost('/api/auth/register', payload);
      if (res && res.ok) {
        window.__SOVEREIGN_STATE__.session = res.session;
        if (res.db) window.__SOVEREIGN_STATE__.db = res.db;
      }
      return res;
    }
    return { ok: false, error: 'Registration requires the Python SQLite server.' };
  }

  function updateProfile(payload) {
    if (isPythonBackend()) {
      const res = syncPost('/api/profile/update', payload);
      if (res && res.ok) {
        window.__SOVEREIGN_STATE__.session = res.session;
        if (res.db) window.__SOVEREIGN_STATE__.db = res.db;
      }
      return res;
    }
    return { ok: false, error: 'Profile updates require the Python SQLite server.' };
  }

  function createReservation(payload) {
    if (isPythonBackend()) {
      const res = syncPost('/api/reservations', payload);
      if (res && res.ok && res.db) window.__SOVEREIGN_STATE__.db = res.db;
      return res;
    }
    return { ok: false, error: 'Reservations require the Python SQLite server.' };
  }

  function updateReservationStatus(resId, status) {
    if (isPythonBackend()) {
      const res = syncPost(`/api/reservations/${encodeURIComponent(resId)}/status`, { status });
      if (res && res.ok && res.db) window.__SOVEREIGN_STATE__.db = res.db;
      return res;
    }
    return { ok: false, error: 'Reservations require the Python SQLite server.' };
  }

  function deleteReservation(resId) {
    if (isPythonBackend()) {
      const res = syncRequest('DELETE', `/api/reservations/${encodeURIComponent(resId)}`);
      if (res && res.ok && res.db) window.__SOVEREIGN_STATE__.db = res.db;
      return res;
    }
    return { ok: false, error: 'Reservations require the Python SQLite server.' };
  }

  function getAnalytics() {
    if (isPythonBackend()) {
      const res = syncRequest('GET', '/api/analytics');
      if (res && res.ok && res.analytics) {
        window.__SOVEREIGN_STATE__.analytics = res.analytics;
        return res.analytics;
      }
      return window.__SOVEREIGN_STATE__.analytics || null;
    }
    return null;
  }

  // Expose Public API
  window.SovereignApp = {
    DAILY_FINE_RATE,
    AVAILABLE_COVER_IMAGES,
    toYMD,
    todayYMD,
    addDaysYMD,
    parseLocalDate,
    formatDisplayDate,
    formatCurrency,
    getDB,
    saveDB,
    resetDB,
    generateId,
    getSession,
    login,
    logout,
    requireAuth,
    calculateFineDetails,
    issueBook,
    returnBook,
    registerMember,
    updateProfile,
    createReservation,
    updateReservationStatus,
    deleteReservation,
    getAnalytics,
    escapeHtml,
    renderHeader,
    renderFooter,
    showToast,
    triggerPrintReport
  };
})(window);
