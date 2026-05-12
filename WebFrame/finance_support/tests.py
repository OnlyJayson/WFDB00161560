from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from .models import CaseNote, Customer, Product, SupportCase


class FinanceSupportTests(TestCase):
    def setUp(self):
        manager_group = Group.objects.create(name="Manager")
        employee_group = Group.objects.create(name="Employee")
        customer_group = Group.objects.create(name="Customer")

        self.manager = User.objects.create_user(
            username="manager",
            password="password",
            email="manager@example.com",
        )
        self.manager.groups.add(manager_group)

        self.employee = User.objects.create_user(
            username="employee",
            password="password",
            email="employee@example.com",
        )
        self.employee.groups.add(employee_group)

        self.customer_user = User.objects.create_user(
            username="customer",
            password="password",
            email="nora@example.com",
        )
        self.customer_user.groups.add(customer_group)

        self.customer = Customer.objects.create(
            name="Nora Walsh",
            email="nora@example.com",
            phone="0871112222",
            account_number="ACC1001",
        )
        self.product = Product.objects.create(name="Credit Card", description="Card support")
        self.case = SupportCase.objects.create(
            customer=self.customer,
            product=self.product,
            title="Card payment declined",
            category="Card",
            priority="High",
            status="Open",
            assigned_to=self.manager,
        )

    def test_start_page_goes_to_login(self):
        response = self.client.get(reverse("finance_support:home"))
        self.assertEqual(response.status_code, 302)

    def test_login_required_for_dashboard(self):
        response = self.client.get(reverse("finance_support:dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_manager_can_see_case_list(self):
        self.client.login(username="manager", password="password")
        response = self.client.get(reverse("finance_support:dashboard"))
        self.assertContains(response, "Card payment declined")

    def test_customer_can_see_own_case(self):
        self.client.login(username="customer", password="password")
        response = self.client.get(reverse("finance_support:dashboard"))
        self.assertContains(response, "Card payment declined")

    def test_create_case(self):
        self.client.login(username="manager", password="password")
        response = self.client.post(
            reverse("finance_support:case_create"),
            {
                "customer": self.customer.id,
                "product": self.product.id,
                "title": "Loan payment query",
                "category": "Loan",
                "priority": "Medium",
                "status": "Open",
                "assigned_to": self.manager.id,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(SupportCase.objects.filter(title="Loan payment query").exists())

    def test_employee_can_edit_case(self):
        self.client.login(username="employee", password="password")
        response = self.client.post(
            reverse("finance_support:case_edit", args=[self.case.id]),
            {
                "customer": self.customer.id,
                "product": self.product.id,
                "title": "Card payment checked",
                "category": "Card",
                "priority": "Medium",
                "status": "In Progress",
                "assigned_to": self.employee.id,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.case.refresh_from_db()
        self.assertEqual(self.case.status, "In Progress")

    def test_employee_cannot_create_case_or_customer(self):
        self.client.login(username="employee", password="password")
        case_response = self.client.get(reverse("finance_support:case_create"))
        customer_response = self.client.get(reverse("finance_support:customer_create"))
        self.assertEqual(case_response.status_code, 302)
        self.assertEqual(customer_response.status_code, 302)

    def test_manager_cannot_delete_case(self):
        self.client.login(username="manager", password="password")
        response = self.client.post(reverse("finance_support:case_delete", args=[self.case.id]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(SupportCase.objects.filter(id=self.case.id).exists())

    def test_customer_can_create_support_case(self):
        self.client.login(username="customer", password="password")
        response = self.client.post(
            reverse("finance_support:customer_case_create"),
            {
                "product": self.product.id,
                "title": "New online banking issue",
                "category": "Online Banking",
                "priority": "Low",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(SupportCase.objects.filter(title="New online banking issue", customer=self.customer).exists())

    def test_customer_can_delete_own_case(self):
        self.client.login(username="customer", password="password")
        response = self.client.post(reverse("finance_support:case_delete", args=[self.case.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(SupportCase.objects.filter(id=self.case.id).exists())

    def test_add_case_note(self):
        self.client.login(username="manager", password="password")
        response = self.client.post(reverse("finance_support:case_detail", args=[self.case.id]), {"note": "Called customer"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(CaseNote.objects.filter(note="Called customer").exists())
