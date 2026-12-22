from sqlalchemy import Column, String, Integer, ForeignKey, Date
from app import db
from sqlalchemy.orm import relationship

class CustomBaseModel(db.Model):
    __abstract__ = True

    def insert(self):
        db.session.add(self)
        db.session.commit()

    def update(self):
        db.session.commit()

    def delete(self):
        db.session.delete(self)
        db.session.commit()


class Landlord(CustomBaseModel):
    __tablename__ = 'landlords'
    id = Column(Integer(), primary_key=True)
    name = Column(String(), nullable=False, unique=True)
    properties = relationship('Property', backref='landlord', lazy=True)

    def format(self):
        return{
            'id': self.id,
            'name': self.name,
        }    

class Property(CustomBaseModel):
    __tablename__ = 'properties'
    id = Column(Integer(), primary_key=True)
    name = Column(String(), nullable=False, unique=True)
    address = Column(String(), nullable=False)
    landlord_id = Column(Integer, ForeignKey('landlords.id'), nullable=False)
    leases = relationship('Lease', backref='property', lazy=True)

    def format(self):
        return{
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'landlord_id': self.landlord_id
        }

class Tenant(CustomBaseModel):
    __tablename__ = 'tenants'
    id = Column(Integer(), primary_key=True)
    name = Column(String(), nullable=False, unique=True)
    leases = relationship('Lease', backref='tenant', lazy=True)

    def format(self):
        return{
            'id': self.id,
            'name': self.name,
        }

class Lease(CustomBaseModel):
    __tablename__ = 'leases'
    id = Column(Integer(), primary_key=True)
    description = Column(String())
    start_date = Column(Date(), nullable=False)
    end_date = Column(Date())
    property_id = Column(Integer, ForeignKey('properties.id'), nullable=False)
    tenant_id = Column(Integer, ForeignKey('tenants.id'), nullable=False)

    def format(self):
        return{
            'id': self.id,
            'description': self.description,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'property_id': self.property_id,
            'tenant_id': self.tenant_id
        }
    
