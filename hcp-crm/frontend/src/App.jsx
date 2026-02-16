import React from 'react';
import LogInteractionScreen from './components/LogInteractionScreen';
import './styles/LogInteractionScreen.css';

function App() {
    return (
        <div className="app">
            {/* Navigation Bar */}
            <nav className="navbar">
                <div className="navbar-brand">
                    <h1>🏥 HCP-CRM</h1>
                </div>
                <div className="navbar-menu">
                    <a href="#" className="nav-link active">Interactions</a>
                    <a href="#" className="nav-link">HCP Directory</a>
                    <a href="#" className="nav-link">Analytics</a>
                    <a href="#" className="nav-link">Settings</a>
                </div>
            </nav>

            {/* Main Content */}
            <main className="main-content">
                <LogInteractionScreen />
            </main>
        </div>
    );
}

export default App;
