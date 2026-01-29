// MyReservationsPage - Buyer view with prominent time remaining

import { useState } from 'react';
import { useReservations } from '../hooks/useReservations';
import { cancelReservation } from '../api/reservations';
import ReservationList from '../components/reservations/ReservationList';
import { RESERVATION_STATUS } from '../constants/status';
import './MyReservationsPage.css';

function MyReservationsPage({ currentUser }) {
    const { reservations, loading, error, refetch } = useReservations(
        currentUser ? { buyer_id: currentUser.id } : {}
    );
    const [cancellingId, setCancellingId] = useState(null);

    const handleCancel = async (reservationId) => {
        if (!currentUser) return;
        setCancellingId(reservationId);
        try {
            await cancelReservation(reservationId, currentUser.id);
            refetch();
        } catch (err) {
            console.error('Cancel failed:', err);
        } finally {
            setCancellingId(null);
        }
    };

    if (!currentUser) {
        return (
            <div className="my-reservations-page">
                <div className="page-message">
                    Select a user to view their reservations.
                </div>
            </div>
        );
    }

    // Separate active from past reservations
    const activeReservations = reservations.filter(r => r.status === RESERVATION_STATUS.ACTIVE);
    const pastReservations = reservations.filter(r => r.status !== RESERVATION_STATUS.ACTIVE);

    return (
        <div className="my-reservations-page">
            <header className="page-header">
                <h1 className="page-title">My Reservations</h1>
                {activeReservations.length > 0 && (
                    <span className="active-count">{activeReservations.length} active</span>
                )}
            </header>

            {loading ? (
                <div className="page-message">Loading reservations...</div>
            ) : error ? (
                <div className="page-message page-error">Error: {error}</div>
            ) : reservations.length === 0 ? (
                <div className="page-message">
                    You haven't reserved any items yet.
                </div>
            ) : (
                <div className="reservations-sections">
                    {activeReservations.length > 0 && (
                        <section className="reservations-section">
                            <h2 className="section-title">Active Reservations</h2>
                            <ReservationList
                                reservations={activeReservations}
                                onCancel={handleCancel}
                                cancellingId={cancellingId}
                            />
                        </section>
                    )}

                    {pastReservations.length > 0 && (
                        <section className="reservations-section">
                            <h2 className="section-title">Past Reservations</h2>
                            <ReservationList reservations={pastReservations} />
                        </section>
                    )}
                </div>
            )}
        </div>
    );
}

export default MyReservationsPage;
