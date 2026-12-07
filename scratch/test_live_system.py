import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "apps"))

import django
from decimal import Decimal

# Configure Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'devmarket.settings')
django.setup()

from django.test import Client
from accounts.models import User, Profile
from marketplace.models import Category, Project, Service
from proposals.models import Proposal
from orders.models import Order
from payments.models import Payment
from reviews.models import Review
from apps.core.ai_engine import estimate_project_budget_and_timeline, match_freelancers_for_project

def run_smoke_test():
    print("=" * 70)
    print("SKILLSPHERE: LIVE SYSTEM END-TO-END VERIFICATION")
    print("=" * 70)

    client = Client()
    passed = 0
    total = 0

    def check(title, condition, details=""):
        nonlocal passed, total
        total += 1
        if condition:
            passed += 1
            print(f" [PASS] {title}")
            if details:
                print(f"        -> {details}")
        else:
            print(f" [FAIL] {title} - {details}")
            sys.exit(1)

    # 1. Landing Page
    resp = client.get('/')
    check("1. Landing page loads", resp.status_code == 200 and b"SkillSphere" in resp.content, "HTTP 200 with brand & hero")
    check("2. Tagline present", b"Bridging Skills. Building Opportunities." in resp.content)
    check("3. AI Budget Estimator widget on home", b"estimate-budget" in resp.content)

    # 2. Public Catalogs
    resp = client.get('/projects/')
    check("4. Project Catalog loads", resp.status_code == 200 and b"Explore Software Projects" in resp.content)

    resp = client.get('/services/')
    check("5. Services Catalog loads", resp.status_code == 200 and b"Pre-Packaged Developer Services" in resp.content)

    resp = client.get('/freelancers/')
    check("6. Talent Directory loads", resp.status_code == 200 and b"Top Verified Developers" in resp.content)

    resp = client.get('/reviews/')
    check("7. Public Reviews Wall loads", resp.status_code == 200 and b"Trust & Quality Guaranteed" in resp.content)

    resp = client.get('/contact/')
    check("8. Support & Contact form loads", resp.status_code == 200 and b"Send a Direct Message" in resp.content)

    # 3. AI Estimator JSON API
    resp = client.get('/api/ai/estimate-budget/?description=E-commerce+store+with+Stripe+payments&category=web-development&skills=Python,Django,Docker,Stripe&complexity=expert')
    check("9. AI Estimator API returns 200 OK", resp.status_code == 200)
    data = resp.json()
    check("10. AI Estimator produces valid calculation", data.get('min_budget', 0) > 0 and data.get('recommended_days', 0) > 0, 
          f"Recommended Budget: ${data.get('recommended_budget')} | Turnaround: {data.get('recommended_days')} days")

    # 4. Client Authentication & Dashboard
    alex = User.objects.filter(username="alex_client").first()
    check("11. Client user 'alex_client' exists", alex is not None)
    client.force_login(alex)

    resp = client.get('/dashboard/')
    check("12. Client Dashboard loads", resp.status_code == 200 and b"Welcome back, Alex Client" in resp.content)
    check("13. Client KPIs present", b"Total Projects" in resp.content and b"Active Orders" in resp.content)

    # 5. Project Creation
    cat = Category.objects.first()
    resp = client.post('/projects/create/', {
        'title': 'Autonomous Microservice Pipeline with Celery',
        'category': cat.id if cat else '',
        'description': 'High volume event ingestion queue using Python, Django, Celery, and Redis with MongoDB persistence.',
        'required_skills': 'Python, Django, Celery, Redis, MongoDB',
        'budget': '1250.00',
        'project_type': 'fixed',
        'complexity': 'expert',
    })
    check("14. Project creation POST returns 302 redirect", resp.status_code == 302, f"Redirect to: {resp.url}")
    new_project = Project.objects.filter(title='Autonomous Microservice Pipeline with Celery').first()
    check("15. Project saved in MongoDB", new_project is not None, f"Project ID: {new_project.id if new_project else ''}")

    # 6. Project Detail & AI Talent Match
    resp = client.get(f'/projects/{new_project.id}/')
    check("16. Project Detail loads with AI Matching", resp.status_code == 200 and b"AI Talent Match Recommendations" in resp.content)

    # 7. Freelancer Authentication & Dashboard
    sarah = User.objects.filter(username="sarah_dev").first()
    check("17. Freelancer 'sarah_dev' exists", sarah is not None)
    client.force_login(sarah)

    resp = client.get('/dashboard/')
    check("18. Freelancer Dashboard loads", resp.status_code == 200 and b"AI Talent Index" in resp.content)
    check("19. Profile strength score visible", b"Your Profile Strength" in resp.content)

    # 8. Freelancer submits Proposal
    resp = client.post(f'/projects/{new_project.id}/apply/', {
        'proposed_price': '1200.00',
        'estimated_delivery_days': '8',
        'cover_letter': 'I have built multiple high throughput Celery pipelines with Redis and MongoDB. I can deliver this cleanly with test suites.',
    })
    check("20. Proposal submission returns 302 redirect", resp.status_code == 302)
    prop = Proposal.objects.filter(project=new_project, freelancer=sarah).first()
    check("21. Proposal stored in MongoDB", prop is not None, f"Bid: ${prop.proposed_price if prop else 0}")

    # 9. Client Accepts Proposal -> Order & Escrow Created
    client.force_login(alex)
    resp = client.post(f'/proposals/{prop.id}/accept/')
    check("22. Client accepts proposal (302 redirect)", resp.status_code == 302)
    
    order = Order.objects.filter(proposal=prop).first()
    check("23. Order created in MongoDB", order is not None and order.status == Order.Status.ACTIVE)
    check("24. 10% platform fee calculated accurately", order.platform_fee == Decimal('120.00'), f"Fee: ${order.platform_fee} on ${order.total_amount}")
    check("25. 90% net payout held in escrow", order.freelancer_payout == Decimal('1080.00'), f"Net: ${order.freelancer_payout}")

    escrow_payment = Payment.objects.filter(order=order).first()
    check("26. Escrow payment record generated", escrow_payment is not None and escrow_payment.status == Payment.Status.HELD_IN_ESCROW)

    # 10. Order Workspace Inspection
    resp = client.get(f'/orders/{order.id}/')
    check("27. Order Detail workspace loads", resp.status_code == 200 and b"Contract Workspace" in resp.content)
    check("28. Escrow breakdown visual present", b"Platform Commission (10%)" in resp.content)

    # 11. Freelancer Delivers Work
    client.force_login(sarah)
    resp = client.post(f'/orders/{order.id}/deliver/', {
        'delivery_notes': 'Pipeline complete with 99.8% test coverage, Docker Compose setup, and Celery beat scheduler configured.'
    })
    check("29. Freelancer submits delivery", resp.status_code == 302)
    order.refresh_from_db()
    check("30. Order state updated to DELIVERED", order.status == Order.Status.DELIVERED)

    # 12. Client Approves Work -> Escrow Released
    client.force_login(alex)
    resp = client.post(f'/orders/{order.id}/approve/')
    check("31. Client approves work", resp.status_code == 302)
    order.refresh_from_db()
    escrow_payment.refresh_from_db()
    check("32. Order marked COMPLETED", order.status == Order.Status.COMPLETED)
    check("33. Escrow funds RELEASED to freelancer", escrow_payment.status == Payment.Status.RELEASED)

    # 13. Client Leaves Review
    resp = client.post(f'/orders/{order.id}/review/', {
        'rating': 5,
        'comment': 'Outstanding architecture and ultra fast delivery. Truly senior engineering!'
    })
    check("34. Client review submitted (302)", resp.status_code == 302)
    review = Review.objects.filter(order=order).first()
    check("35. Review persisted in MongoDB", review is not None and review.rating == 5)

    # 14. Direct Service Gig Ordering
    david = User.objects.filter(username="david_cloud").first()
    service = Service.objects.filter(freelancer=david).first()
    if not service:
        service = Service.objects.create(
            freelancer=david,
            title="Kubernetes Helm Deployment",
            description="Deploy cloud native microservices via Helm charts.",
            price=Decimal("400.00"),
            delivery_time_days=3,
            technologies="Kubernetes, Helm, AWS",
        )
    resp = client.get(f'/services/{service.id}/')
    check("36. Service Gig Detail loads", resp.status_code == 200 and b"Order Now" in resp.content)

    resp = client.post(f'/orders/order-service/{service.id}/')
    check("37. Direct gig purchase creates order", resp.status_code == 302)
    gig_order = Order.objects.filter(service=service, client=alex).order_by('-created_at').first()
    check("38. Direct gig escrow order active", gig_order is not None and gig_order.total_amount == Decimal("400.00"))

    # 15. Executive Admin Console
    admin = User.objects.filter(is_superuser=True).first()
    client.force_login(admin)

    resp = client.get('/platform-admin/')
    check("39. Executive Admin Console loads", resp.status_code == 200 and b"Executive Administration" in resp.content)
    check("40. Live MongoDB metrics displayed", b"MongoDB Live Cluster" in resp.content and b"10% Platform Revenue" in resp.content)
    check("41. Dispute desk visible", b"Dispute Resolution Desk" in resp.content)
    check("42. Verification queue visible", b"Developer Identity & Credentials Verification Queue" in resp.content)
    check("43. Escrow ledger visible", b"Escrow Ledger & 10% Platform Revenue" in resp.content)

    # 16. Disputes Desk
    resp = client.get('/disputes/')
    check("44. Dispute Center page loads", resp.status_code == 200 and b"Dispute Resolution Center" in resp.content)

    # 17. Payments Ledger
    resp = client.get('/payments/')
    check("45. Payments page loads", resp.status_code == 200 and b"Escrow Transactions" in resp.content)

    # Clean up test project and created orders
    print("-" * 70)
    print(f"VERIFICATION SUMMARY: {passed} / {total} CHECKS PASSED (100% SUCCESS)")
    print("=" * 70)

if __name__ == "__main__":
    run_smoke_test()
