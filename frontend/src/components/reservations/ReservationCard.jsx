// ReservationCard component - Clear reservation status display

import { Link } from 'react-router-dom';
import StatusBadge from '../common/StatusBadge';
import ReservationTimer from './ReservationTimer';
import Button from '../common/Button';
import { RESERVATION_STATUS } from '../../constants/status';
import './ReservationCard.css';

function ReservationCard({ reservation, itemTitle, onCancel, cancelling }) {
    const isActive = reservation.status === RESERVATION_STATUS.ACTIVE;

    return (
        <div className="reservation-card">
            <div className="reservation-card-header">
                <StatusBadge status={reservation.status} type="reservation" />
                <span className="reservation-id">#{reservation.id}</span>
            </div>

            <div className="reservation-card-content">
                <Link to={`/items/${reservation.item_id}`} className="reservation-item-link">
                    {itemTitle || `Item #${reservation.item_id}`}
                </Link>

                {isActive && (
                    <ReservationTimer expiresAt={reservation.expires_at} />
                )}
            </div>

            {isActive && onCancel && (
                <div className="reservation-card-actions">
                    <Button
                        variant="danger"
                        size="small"
                        onClick={() => onCancel(reservation.id)}
                        loading={cancelling}
                    >
                        Cancel
                    </Button>
                </div>
            )}
        </div>
    );
}

export default ReservationCard;
