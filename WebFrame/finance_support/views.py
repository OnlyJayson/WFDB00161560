from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CaseNoteForm, CustomerForm, CustomerSupportCaseForm, SupportCaseForm
from .models import Customer, Product, SupportCase


def in_group(user, group_name):
    return user.groups.filter(name=group_name).exists()


def is_manager(user):
    return user.is_superuser or in_group(user, "Manager")


def is_employee(user):
    return in_group(user, "Employee")


def can_see_staff_pages(user):
    return is_manager(user) or is_employee(user)


def can_create_cases(user):
    return is_manager(user)


def can_edit_cases(user):
    return is_manager(user) or is_employee(user)


def can_delete_case(user, case=None):
    if user.is_superuser:
        return True

    if case is None:
        return False

    return not can_see_staff_pages(user) and case.customer.email == user.email


def can_view_customers(user):
    return is_manager(user) or is_employee(user)


def can_create_customers(user):
    return is_manager(user)


def permission_context(user):
    return {
        "can_manage": can_see_staff_pages(user),
        "can_create_case": can_create_cases(user),
        "can_edit_case": can_edit_cases(user),
        "can_delete_case": can_delete_case(user),
        "can_view_customers": can_view_customers(user),
        "can_create_customer": can_create_customers(user),
    }


def user_cases(user):
    if can_see_staff_pages(user):
        return SupportCase.objects.all()

    return SupportCase.objects.filter(customer__email=user.email)


@login_required
def dashboard(request):
    cases = user_cases(request.user).order_by("-created_at")
    status = request.GET.get("status", "")
    search = request.GET.get("search", "")

    if status:
        cases = cases.filter(status=status)

    if search:
        cases = cases.filter(title__icontains=search)

    context = {
        "cases": cases,
        "customers": Customer.objects.count(),
        "products": Product.objects.count(),
        "open_cases": user_cases(request.user).filter(status="Open").count(),
        "status": status,
        "search": search,
    }
    context.update(permission_context(request.user))
    return render(request, "dashboard/index.html", context)


@login_required
def case_detail(request, case_id):
    case = get_object_or_404(user_cases(request.user), pk=case_id)
    form = CaseNoteForm()

    if request.method == "POST":
        form = CaseNoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.case = case
            note.author = request.user
            note.save()
            return redirect("finance_support:case_detail", case_id=case.id)

    return render(
        request,
        "dashboard/case_detail.html",
        {
            "case": case,
            "form": form,
            **permission_context(request.user),
            "can_delete_this_case": can_delete_case(request.user, case),
        },
    )


@login_required
def case_create(request):
    if not can_create_cases(request.user):
        return redirect("finance_support:dashboard")

    form = SupportCaseForm()

    if request.method == "POST":
        form = SupportCaseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("finance_support:dashboard")

    return render(
        request,
        "dashboard/form.html",
        {"form": form, "title": "Create Case", **permission_context(request.user)},
    )


@login_required
def case_edit(request, case_id):
    case = get_object_or_404(user_cases(request.user), pk=case_id)

    if not can_edit_cases(request.user):
        return redirect("finance_support:case_detail", case_id=case.id)

    form = SupportCaseForm(instance=case)

    if request.method == "POST":
        form = SupportCaseForm(request.POST, instance=case)
        if form.is_valid():
            form.save()
            return redirect("finance_support:case_detail", case_id=case.id)

    return render(request, "dashboard/form.html", {"form": form, "title": "Edit Case", **permission_context(request.user)})


@login_required
def case_delete(request, case_id):
    case = get_object_or_404(user_cases(request.user), pk=case_id)

    if not can_delete_case(request.user, case):
        return redirect("finance_support:case_detail", case_id=case.id)

    if request.method == "POST":
        case.delete()
        return redirect("finance_support:dashboard")

    return render(request, "dashboard/delete.html", {"case": case, **permission_context(request.user)})


@login_required
def customer_case_create(request):
    if can_see_staff_pages(request.user):
        return redirect("finance_support:dashboard")

    customer, created = Customer.objects.get_or_create(
        email=request.user.email,
        defaults={
            "name": request.user.get_full_name() or request.user.username,
            "phone": "Not provided",
            "account_number": "WEB-" + request.user.username,
        },
    )

    form = CustomerSupportCaseForm()

    if request.method == "POST":
        form = CustomerSupportCaseForm(request.POST)
        if form.is_valid():
            case = form.save(commit=False)
            case.customer = customer
            case.status = "Open"
            case.save()
            return redirect("finance_support:dashboard")

    return render(
        request,
        "dashboard/form.html",
        {"form": form, "title": "New Support Case", **permission_context(request.user)},
    )


@login_required
def customer_list(request):
    if not can_view_customers(request.user):
        return redirect("finance_support:dashboard")

    customers = Customer.objects.all().order_by("name")
    return render(request, "manager/customers.html", {"customers": customers, **permission_context(request.user)})


@login_required
def customer_create(request):
    if not can_create_customers(request.user):
        return redirect("finance_support:dashboard")

    form = CustomerForm()

    if request.method == "POST":
        form = CustomerForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("finance_support:customers")

    return render(request, "dashboard/form.html", {"form": form, "title": "Add Customer", **permission_context(request.user)})
