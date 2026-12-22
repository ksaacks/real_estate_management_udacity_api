import os
import unittest
import json
from dotenv import load_dotenv

load_dotenv()
os.environ['UNITTEST_RUNNING'] = '1'

from app import app, db, setup_db
from models import Landlord, Property, Tenant, Lease

TEST_DATABASE_URL = os.getenv('TEST_DATABASE_URL')
if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL is not set in .env")

setup_db(app, TEST_DATABASE_URL)


class RealEstateTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('TEST_DATABASE_URL')

        if not self.app.config['SQLALCHEMY_DATABASE_URI']:
            raise RuntimeError("TEST_DATABASE_URL is not set in .env")

        self.client = self.app.test_client()
        self.manager_token = os.getenv('MANAGER_TOKEN')
        self.agent_token = os.getenv('AGENT_TOKEN')
        
        # Manager has full authorisation, while Agent has read authorisation only
        self.manager_header = {'Authorization': f'Bearer {self.manager_token}'}
        self.agent_header = {'Authorization': f'Bearer {self.agent_token}'}

        with self.app.app_context():
            db.engine.dispose()
            db.drop_all()
            db.create_all()

            seed_landlord = Landlord(
                name='Peter Pan'
            )
            seed_landlord.insert()
            self.seed_landlord_id = seed_landlord.id

            removable_landlord = Landlord(
                name='Captain Hook'
            )
            removable_landlord.insert()
            self.removable_landlord_id = removable_landlord.id

            seed_property = Property(
                name='Lost Boys Mansion',
                address='Neverland',
                landlord_id=self.seed_landlord_id
            )
            seed_property.insert()
            self.seed_property_id = seed_property.id

            removable_property = Property(
                name="Hooks Ship",
                address="Skeleton Bay",
                landlord_id=self.seed_landlord_id
            )
            removable_property.insert()
            self.removable_property_id = removable_property.id

            seed_tenant = Tenant(
                name='Tinker Bell'
            )
            seed_tenant.insert()
            self.seed_tenant_id = seed_tenant.id

            removable_tenant = Tenant(
                name='Tick Tock Croc'
            )
            removable_tenant.insert()
            self.removable_tenant_id = removable_tenant.id

            seed_lease = Lease(
                description='Never Contract',
                start_date='2027-01-01',
                end_date='2028-12-31',
                property_id=self.seed_property_id,
                tenant_id=self.seed_tenant_id
            )
            seed_lease.insert()
            self.seed_lease_id = seed_lease.id

            removable_lease = Lease(
                description="No Hooks Attached",
                start_date='2027-01-01',
                end_date='2028-12-31',
                property_id=self.seed_property_id,
                tenant_id=self.seed_tenant_id
            )
            removable_lease.insert()
            self.removable_lease_id = removable_lease.id

        self.new_landlord = {
            'name': 'John Doe'
        }

        self.new_property = {
            'name': 'Johns House',
            'address': 'Johns Neighbourhood',
            'landlord_id': self.seed_landlord_id
        }

        self.new_tenant = {
            'name': 'Johns Tenant'
        }

        self.new_lease = {
            'description': 'Johns Contract',
            'start_date': '2025-01-01',
            'end_date': '2028-12-31',
            'property_id': self.seed_property_id,
            'tenant_id': self.seed_tenant_id
        }

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()


# Landlord Enpoint Tests

    # GET /landlords
    def test_get_landlords_all(self):
        """200: Return all landlords."""
        res = self.client.get('/landlords', headers=self.agent_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertIsInstance(data['landlords'], list)
        self.assertGreaterEqual(data['total_landlords'], 1)

    def test_get_landlords_all_no_header(self):
        """401: Request landlords without authorisation header."""
        res = self.client.get('/landlords')
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 401)
        self.assertFalse(data['success'])

    # GET /landlords/{landlord_id}
    def test_get_landlord_by_id(self):
        """200: Return given landlord."""
        res = self.client.get(f'/landlords/{self.seed_landlord_id}', headers=self.manager_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertIsInstance(data['landlord'], dict)
        self.assertEqual(data['landlord']['id'], self.seed_landlord_id)

    def test_get_landlord_id_not_found(self):
        """404: Landlord not found."""
        res = self.client.get(f'/landlords/999999', headers=self.manager_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 404)
        self.assertFalse(data['success'])

    # POST /landlords
    def test_create_landlord_success(self):
        """201: Create new landlord."""
        res = self.client.post(
            '/landlords',
            json=self.new_landlord,
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 201)
        self.assertTrue(data['success'])
        self.assertEqual(data['landlord']['name'], 'John Doe')
    
    def test_create_duplicate_landlord_error(self):
        """409: Duplicate landlord."""
        res = self.client.post(
            '/landlords',
            json={'name': 'Peter Pan'},
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 409)
        self.assertFalse(data['success'])

    def test_post_landlord_unauthorised(self):
        """403: Post landlord without authorisation."""
        res = self.client.post(
            '/landlords',
            json=self.new_landlord,
            headers=self.agent_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 403)
        self.assertFalse(data['success'])

    # PATCH /landlords
    def test_update_landlord_success(self):
        """200: Update landlord data."""
        res = self.client.patch(
            f'/landlords/{self.seed_landlord_id}',
            json={'name': 'Peter Parker'},
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertEqual(data['landlord']['name'], 'Peter Parker')

    def test_update_landlord_id_not_found(self):
        """404: Landlord not found."""
        res = self.client.patch(
            f'/landlords/999999',
            json={'name': 'Peter Parker'},
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 404)
        self.assertFalse(data['success'])

    # DELETE /landlords
    def test_delete_landlord_success(self):
        """200: Delete landlord data."""
        res = self.client.delete(
            f'/landlords/{self.removable_landlord_id}',
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertEqual(data['deleted'], self.removable_landlord_id)

    def test_delete_landlord_linked_to_property(self):
        """422: Unprocessable as landlord is linked to a property."""
        res = self.client.delete(
            f'/landlords/{self.seed_landlord_id}',
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 422)
        self.assertFalse(data['success'])        

    def test_delete_landlord_unathorised(self):
        """403: Delete landlord without authorisation."""
        res = self.client.delete(
            f'/landlords/{self.removable_landlord_id}',
            headers=self.agent_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 403)
        self.assertFalse(data['success'])


# Property Enpoint Tests

    # GET /properties
    def test_get_properties_all(self):
        """200: Return all properties."""
        res = self.client.get('/properties', headers=self.agent_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertIsInstance(data['properties'], list)
        self.assertGreaterEqual(data['total_properties'], 1)

    def test_get_properties_all_no_header(self):
        """401: Request properties without authorisation header."""
        res = self.client.get('/properties')
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 401)
        self.assertFalse(data['success'])

    # GET /properties/{property_id}
    def test_get_property_by_id(self):
        """200: Return given property."""
        res = self.client.get(f'/properties/{self.seed_property_id}', headers=self.manager_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertIsInstance(data['property'], dict)
        self.assertEqual(data['property']['id'], self.seed_property_id)

    def test_get_property_id_not_found(self):
        """404: Property not found."""
        res = self.client.get(f'/properties/999999', headers=self.manager_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 404)
        self.assertFalse(data['success'])

    # POST /properties
    def test_create_property_success(self):
        """201: Create new property."""
        res = self.client.post(
            '/properties',
            json=self.new_property,
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 201)
        self.assertTrue(data['success'])
        self.assertEqual(data['property']['name'], 'Johns House')
    
    def test_create_duplicate_property_error(self):
        """409: Duplicate property."""
        res = self.client.post(
            '/properties',
            json={
                'name': 'Lost Boys Mansion',
                'address': 'Neverland',
                'landlord_id': self.seed_landlord_id
            },
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 409)
        self.assertFalse(data['success'])

    def test_post_property_unauthorised(self):
        """403: Post property without authorisation."""
        res = self.client.post(
            '/properties',
            json=self.new_property,
            headers=self.agent_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 403)
        self.assertFalse(data['success'])

    # PATCH /properties
    def test_update_property_success(self):
        """200: Update property data."""
        res = self.client.patch(
            f'/properties/{self.seed_property_id}',
            json={'name': 'Peters House'},
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertEqual(data['property']['name'], 'Peters House')

    def test_update_property_id_not_found(self):
        """404: Property not found."""
        res = self.client.patch(
            f'/properties/999999',
            json={'name': 'Peters House'},
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 404)
        self.assertFalse(data['success'])

    # DELETE /properties
    def test_delete_property_success(self):
        """200: Delete property data."""
        res = self.client.delete(
            f'/properties/{self.removable_property_id}',
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertEqual(data['deleted'], self.removable_property_id)

    def test_delete_property_unathorised(self):
        """403: Delete property without authorisation."""
        res = self.client.delete(
            f'/properties/{self.removable_property_id}',
            headers=self.agent_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 403)
        self.assertFalse(data['success'])

# Tenant Enpoint Tests

    # GET /tenants
    def test_get_tenants_all(self):
        """200: Return all tenants."""
        res = self.client.get('/tenants', headers=self.agent_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertIsInstance(data['tenants'], list)
        self.assertGreaterEqual(data['total_tenants'], 1)

    def test_get_tenants_all_no_header(self):
        """401: Request tenants without authorisation header."""
        res = self.client.get('/tenants')
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 401)
        self.assertFalse(data['success'])

    # GET /tenants/{tenant_id}
    def test_get_tenant_by_id(self):
        """200: Return given tenant."""
        res = self.client.get(f'/tenants/{self.seed_tenant_id}', headers=self.manager_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertIsInstance(data['tenant'], dict)
        self.assertEqual(data['tenant']['id'], self.seed_tenant_id)

    def test_get_tenant_id_not_found(self):
        """404: Tenant not found."""
        res = self.client.get(f'/tenants/999999', headers=self.manager_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 404)
        self.assertFalse(data['success'])

    # POST /tenants
    def test_create_tenant_success(self):
        """201: Create new tenant."""
        res = self.client.post(
            '/tenants',
            json=self.new_tenant,
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 201)
        self.assertTrue(data['success'])
        self.assertEqual(data['tenant']['name'], 'Johns Tenant')
    
    def test_create_duplicate_tenant_error(self):
        """409: Duplicate tenant."""
        res = self.client.post(
            '/tenants',
            json={'name': 'Tinker Bell'},
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 409)
        self.assertFalse(data['success'])

    def test_post_tenant_unauthorised(self):
        """403: Post tenant without authorisation."""
        res = self.client.post(
            '/tenants',
            json=self.new_tenant,
            headers=self.agent_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 403)
        self.assertFalse(data['success'])

    # PATCH /tenants
    def test_update_tenant_success(self):
        """200: Update tenant data."""
        res = self.client.patch(
            f'/tenants/{self.seed_tenant_id}',
            json={'name': 'Tinkerbell'},
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertEqual(data['tenant']['name'], 'Tinkerbell')

    def test_update_tenant_id_not_found(self):
        """404: Tenant not found."""
        res = self.client.patch(
            f'/tenants/999999',
            json={'name': 'Tinkerbell'},
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 404)
        self.assertFalse(data['success'])

    # DELETE /tenants
    def test_delete_tenant_success(self):
        """200: Delete tenant data."""
        res = self.client.delete(
            f'/tenants/{self.removable_tenant_id}',
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertEqual(data['deleted'], self.removable_tenant_id)

    def test_delete_tenant_unathorised(self):
        """403: Delete tenant without authorisation."""
        res = self.client.delete(
            f'/tenants/{self.removable_tenant_id}',
            headers=self.agent_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 403)
        self.assertFalse(data['success'])


# Lease Enpoint Tests

    # GET /leases
    def test_get_leases_all(self):
        """200: Return all leases."""
        res = self.client.get('/leases', headers=self.agent_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertIsInstance(data['leases'], list)
        self.assertGreaterEqual(data['total_leases'], 1)

    def test_get_leases_all_no_header(self):
        """401: Request leases without authorisation header."""
        res = self.client.get('/leases')
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 401)
        self.assertFalse(data['success'])

    # GET /leases/{lease_id}
    def test_get_lease_by_id(self):
        """200: Return given lease."""
        res = self.client.get(f'/leases/{self.seed_lease_id}', headers=self.manager_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertIsInstance(data['lease'], dict)
        self.assertEqual(data['lease']['id'], self.seed_lease_id)

    def test_get_lease_id_not_found(self):
        """404: Lease not found."""
        res = self.client.get(f'/leases/999999', headers=self.manager_header)
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 404)
        self.assertFalse(data['success'])

    #POST /leases
    def test_create_lease_success(self):
        """201: Create new lease."""
        res = self.client.post(
            '/leases',
            json=self.new_lease,
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 201)
        self.assertTrue(data['success'])
        self.assertEqual(data['lease']['description'], 'Johns Contract')
    
    def test_create_duplicate_lease_error(self):
        """409: Duplicate lease."""
        res = self.client.post(
            '/leases',
            json={
                'description': 'Never Contract',
                'start_date': '2027-01-01',
                'end_date': '2028-12-31',
                'property_id': self.seed_property_id,
                'tenant_id': self.seed_tenant_id
            },
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 409)
        self.assertFalse(data['success'])

    def test_post_lease_unauthorised(self):
        """403: Post lease without authorisation."""
        res = self.client.post(
            '/leases',
            json=self.new_lease,
            headers=self.agent_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 403)
        self.assertFalse(data['success'])

    # PATCH /leases
    def test_update_lease_success(self):
        """200: Update lease data."""
        res = self.client.patch(
            f'/leases/{self.seed_lease_id}',
            json={'start_date': '2027-02-01'},
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertEqual(data['lease']['start_date'], '2027-02-01')

    def test_update_lease_id_not_found(self):
        """404: lease not found."""
        res = self.client.patch(
            f'/leases/999999',
            json={'description': 'Hooks Detached'},
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 404)
        self.assertFalse(data['success'])

    # DELETE /leases
    def test_delete_lease_success(self):
        """200: Delete lease data."""
        res = self.client.delete(
            f'/leases/{self.removable_lease_id}',
            headers=self.manager_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 200)
        self.assertTrue(data['success'])
        self.assertEqual(data['deleted'], self.removable_lease_id)

    def test_delete_lease_unathorised(self):
        """403: Delete lease without authorisation."""
        res = self.client.delete(
            f'/leases/{self.removable_lease_id}',
            headers=self.agent_header
        )
        data = json.loads(res.data)

        self.assertEqual(res.status_code, 403)
        self.assertFalse(data['success'])


if __name__ == "__main__":
    unittest.main()