import asyncio
import unittest

from pydantic import ValidationError

from app.core.exceptions import BadRequestException
from app.models.department_ward import DepartmentWard
from app.models.employee import Employee
from app.models.employee_type import EmployeeType
from app.models.level import Level
from app.models.service import Service
from app.models.user import User
from app.repositories.department_ward_repository import DepartmentWardRepository
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.employee_type_repository import EmployeeTypeRepository
from app.repositories.level_repository import LevelRepository
from app.repositories.service_repository import ServiceRepository
from app.routers.dashboard_router import _admin_dashboard
from app.schemas.required_employee_schema import RequiredEmployeeCreate


class FakeDb:
    def __init__(self):
        self.flush_count = 0

    async def flush(self):
        self.flush_count += 1


class Phase7HardeningTests(unittest.TestCase):
    def test_fiscal_year_is_flexible_validated_string(self):
        valid = RequiredEmployeeCreate(
            department_ward_id=1,
            required_count=1,
            fiscal_year="2081/82",
        )
        self.assertEqual(valid.fiscal_year, "2081/82")

        with self.assertRaises(ValidationError):
            RequiredEmployeeCreate(
                department_ward_id=1,
                required_count=1,
                fiscal_year="2081-82",
            )

    def test_required_count_cannot_be_negative(self):
        with self.assertRaises(ValidationError):
            RequiredEmployeeCreate(department_ward_id=1, required_count=-1)

    def test_master_data_delete_methods_are_soft_deletes(self):
        async def run():
            db = FakeDb()

            dept = DepartmentWard(name="HR", type="department", is_active=True)
            await DepartmentWardRepository(db).delete(dept)
            self.assertFalse(dept.is_active)

            service = Service(name="General", is_active=True)
            await ServiceRepository(db).delete(service)
            self.assertFalse(service.is_active)

            level = Level(name="Officer", is_active=True)
            await LevelRepository(db).delete(level)
            self.assertFalse(level.is_active)

            employee_type = EmployeeType(name="Permanent", is_active=True)
            await EmployeeTypeRepository(db).delete(employee_type)
            self.assertFalse(employee_type.is_active)

            self.assertEqual(db.flush_count, 4)

        asyncio.run(run())

    def test_employee_delete_marks_status_deleted(self):
        async def run():
            db = FakeDb()
            employee = Employee(
                emp_id="EMP-001",
                first_name="Test",
                last_name="Employee",
                department_ward_id=1,
                status="active",
            )

            await EmployeeRepository(db).delete(employee)

            self.assertEqual(employee.status, EmployeeRepository.DELETED_STATUS)
            self.assertEqual(db.flush_count, 1)

        asyncio.run(run())

    def test_user_model_defines_active_admin_partial_unique_index(self):
        index = next(
            (
                idx
                for idx in User.__table__.indexes
                if idx.name == "uq_active_admin_per_department"
            ),
            None,
        )

        self.assertIsNotNone(index)
        self.assertTrue(index.unique)
        where_clause = str(index.dialect_options["postgresql"]["where"])
        self.assertIn("role = 'admin'", where_clause)
        self.assertIn("is_active = true", where_clause)

    def test_admin_dashboard_rejects_admin_without_department(self):
        async def run():
            user = User(
                email="admin@example.com",
                password_hash="hash",
                role="admin",
                is_active=True,
                department_ward_id=None,
            )

            with self.assertRaises(BadRequestException):
                await _admin_dashboard(object(), user)

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
