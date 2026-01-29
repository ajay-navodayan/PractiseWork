// Main App component

import { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { getUsers } from './api/users';
import Header from './components/common/Header';
import Footer from './components/common/Footer';
import HomePage from './pages/HomePage';
import ItemListPage from './pages/ItemListPage';
import ItemDetailPage from './pages/ItemDetailPage';
import CreateItemPage from './pages/CreateItemPage';
import MyItemsPage from './pages/MyItemsPage';
import MyReservationsPage from './pages/MyReservationsPage';
import './App.css';

function App() {
  const [users, setUsers] = useState([]);
  const [currentUser, setCurrentUser] = useState(null);
  const [showUserPicker, setShowUserPicker] = useState(false);

  useEffect(() => {
    getUsers()
      .then(data => {
        setUsers(data);
        if (data.length > 0) {
          setCurrentUser(data[0]);
        }
      })
      .catch(console.error);
  }, []);

  const handleUserChange = () => {
    setShowUserPicker(true);
  };

  const selectUser = (user) => {
    setCurrentUser(user);
    setShowUserPicker(false);
  };

  return (
    <BrowserRouter>
      <div className="app">
        <Header currentUser={currentUser} onUserChange={handleUserChange} />

        <main className="main-content">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/items" element={<ItemListPage currentUser={currentUser} />} />
            <Route path="/items/new" element={<CreateItemPage currentUser={currentUser} />} />
            <Route path="/items/:id" element={<ItemDetailPage currentUser={currentUser} />} />
            <Route path="/my-items" element={<MyItemsPage currentUser={currentUser} />} />
            <Route path="/my-reservations" element={<MyReservationsPage currentUser={currentUser} />} />
          </Routes>
        </main>

        <Footer />

        {showUserPicker && (
          <div className="modal-overlay" onClick={() => setShowUserPicker(false)}>
            <div className="modal" onClick={e => e.stopPropagation()}>
              <h2>Switch User</h2>
              <p className="modal-subtitle">Select who you want to act as</p>
              <div className="user-list">
                {users.map(user => (
                  <button
                    key={user.id}
                    className={`user-option ${currentUser?.id === user.id ? 'active' : ''}`}
                    onClick={() => selectUser(user)}
                  >
                    <div className="user-avatar">👤</div>
                    <div className="user-details">
                      <span className="user-name">{user.name}</span>
                      <span className="user-email">{user.email}</span>
                    </div>
                  </button>
                ))}
              </div>
              <button className="modal-close" onClick={() => setShowUserPicker(false)}>
                Cancel
              </button>
            </div>
          </div>
        )}
      </div>
    </BrowserRouter>
  );
}

export default App;
