import { useEffect } from "react";
import "./Notification.css";

export default function Notification({ message, visible, onClose }) {
    useEffect(() => {
        if (visible) {
            const timer = setTimeout(() => {
                onClose();
            }, 4000);
            return () => clearTimeout(timer);
        }
    }, [visible, onClose]);

    if (!visible) return null;

    return (
        <div className="notification">
            <div className="notification-content">
                <span className="notification-icon">✅</span>
                <span className="notification-message">{message}</span>
            </div>
        </div>
    );
}
