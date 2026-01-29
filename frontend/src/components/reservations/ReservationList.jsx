// ReservationList component

import ReservationCard from './ReservationCard';
import './ReservationList.css';

function ReservationList({ reservations, loading, error, onCancel, cancellingId, emptyMessage = 'No reservations' }) {
    if (loading) {
        return <div className="reservation-list-message">Loading reservations...</div>;
    }

    if (error) {
        return <div className="reservation-list-message reservation-list-error">Error: {error}</div>;
    }

    if (!reservations || reservations.length === 0) {
        return <div className="reservation-list-message">{emptyMessage}</div>;
    }

    return (
        <div className="reservation-list">
            {reservations.map(reservation => (
                <ReservationCard
                    key={reservation.id}
                    reservation={reservation}
                    onCancel={onCancel}
                    cancelling={cancellingId === reservation.id}
                />
            ))}
        </div>
    );
}

export default ReservationList;
