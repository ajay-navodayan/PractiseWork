// ItemCard component - Clear, functional item display

import { Link } from 'react-router-dom';
import StatusBadge from '../common/StatusBadge';
import Button from '../common/Button';
import { ITEM_STATUS } from '../../constants/status';
import './ItemCard.css';

function ItemCard({ item, showActions = true, currentUser, onReserve }) {
    const formatPrice = (price) => {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD'
        }).format(price);
    };

    const isAvailable = item.status === ITEM_STATUS.AVAILABLE;
    const isReserved = item.status === ITEM_STATUS.RESERVED;
    const isSold = item.status === ITEM_STATUS.SOLD;
    const isOwner = currentUser && item.seller_id === currentUser.id;

    const getActionButton = () => {
        if (!showActions) return null;

        if (isSold) {
            return <Button variant="secondary" size="small" disabled>Sold</Button>;
        }

        if (isReserved) {
            if (isOwner) {
                // Seller can manage the reservation (confirm/cancel)
                return <Link to={`/items/${item.id}`}><Button variant="primary" size="small">Manage</Button></Link>;
            }
            return <Button variant="secondary" size="small" disabled>Reserved</Button>;
        }

        if (isAvailable) {
            if (isOwner) {
                return <Link to={`/items/${item.id}`}><Button variant="secondary" size="small">View</Button></Link>;
            }
            return <Link to={`/items/${item.id}`}><Button variant="primary" size="small">Reserve</Button></Link>;
        }

        return null;
    };

    return (
        <div className={`item-card ${isSold ? 'item-card-sold' : ''}`}>
            <Link to={`/items/${item.id}`} className="item-card-link">
                <div className="item-card-header">
                    <StatusBadge status={item.status} type="item" />
                    {item.category_name && (
                        <span className="item-category">{item.category_name}</span>
                    )}
                </div>

                <h3 className="item-title">{item.title}</h3>

                <div className="item-price">{formatPrice(item.price)}</div>
            </Link>

            <div className="item-card-footer">
                {getActionButton()}
            </div>
        </div>
    );
}

export default ItemCard;
