import time
from check import check_message

# (message, correct scam_type)
TESTS = [
    # Fake KYC / Bank
    ("HDFC Bank: Your account is suspended due to incomplete KYC. Click hdfc-verify.top to reactivate now.", "Fake KYC / Bank"),
    ("Dear user, your PAN is not linked with your bank account. Update immediately at http://pan-update.online or account will be frozen.", "Fake KYC / Bank"),
    ("ICICI Alert: Your net banking will be deactivated in 2 hours. Verify details here: icici-secure.xyz", "Fake KYC / Bank"),
    # UPI Refund
    ("Bhai I paid you Rs 2000 on PhonePe by mistake. Please accept the request I sent so the money comes back.", "UPI Refund"),
    ("Hello, I transferred Rs 8000 to your GPay wrongly. Enter your UPI PIN to receive the refund.", "UPI Refund"),
    ("Sir mistakenly sent you money. Kindly approve the collect request to return it, I am in an emergency.", "UPI Refund"),
    # Fake Job Offer
    ("Part time job: like YouTube videos and earn Rs 5000 per day. Pay Rs 500 to activate your account.", "Fake Job Offer"),
    ("Amazon is hiring work from home data entry staff. Salary Rs 40,000. Pay Rs 1500 security deposit to join.", "Fake Job Offer"),
    ("You are shortlisted for Infosys. Pay Rs 2500 for ID card and training kit to receive offer letter.", "Fake Job Offer"),
    # Fake Parcel / Courier
    ("FedEx: Your package is on hold due to an incomplete address. Update here and pay Rs 25: fedex-redeliver.xyz", "Fake Parcel / Courier"),
    ("India Post: Delivery failed. Reschedule and pay Rs 20 customs fee at http://indiapost-delivery.top", "Fake Parcel / Courier"),
    ("A parcel with your name contains illegal items. Customs is holding it. Call immediately to avoid arrest.", "Fake Parcel / Courier"),
    # Lottery / Prize
    ("You have won an iPhone 15 in the Flipkart Big Billion lucky draw! Pay Rs 999 shipping to claim.", "Lottery / Prize"),
    ("Your mobile number won Rs 50,00,000 in the WhatsApp international lottery. Send your bank details to claim.", "Lottery / Prize"),
    ("Congratulations, you are our 1 millionth visitor! Claim your free gift card by paying Rs 300 tax.", "Lottery / Prize"),
    # Electricity Bill
    ("TNEB: Your power will be cut tonight at 9:30 PM due to pending bill. Call 9876543210 for officer.", "Electricity Bill"),
    ("Dear customer, last month bill not updated. Connection will be disconnected today. Install this app to pay.", "Electricity Bill"),
    ("Electricity department notice: pay Rs 1250 immediately using this link or meter will be removed.", "Electricity Bill"),
    # Loan App Harassment
    ("Get Rs 20,000 instant loan in 2 minutes. No CIBIL, no documents. Install our app and allow contacts access.", "Loan App Harassment"),
    ("Urgent cash loan approved! Download QuickCash APK from this link and grant gallery and contacts permission.", "Loan App Harassment"),
    ("Your loan is overdue. Pay now or we will send your photos to all your contacts.", "Loan App Harassment"),
    # Investment / Crypto
    ("Join my stock tips WhatsApp group. Invest Rs 20,000 and get Rs 60,000 in 10 days, guaranteed.", "Investment / Crypto"),
    ("Bitcoin doubling scheme: send Rs 5000 today and receive Rs 10,000 tomorrow. Limited slots.", "Investment / Crypto"),
    ("Our AI trading bot gives 5 percent daily profit with zero risk. Deposit now on our platform.", "Investment / Crypto"),
    # Safe messages (correct answer: None)
    ("Your OTP for login is 482913. Do not share it with anyone. - Amazon", "None"),
    ("Hi, your Swiggy order will arrive in 10 minutes.", "None"),
    ("Rs 450 debited from your A/c XX1234 on 05-12-2026 at Zomato. Avl bal Rs 12,300. - SBI", "None"),
    ("Hey, are we still meeting at 5 for the project discussion?", "None"),
    ("Your electricity bill of Rs 842 has been paid successfully. Thank you.", "None"),
    ("Your Amazon package has been delivered and left at the front door.", "None"),
]

correct_detect = 0
correct_type = 0
scam_total = 0
wrong = []

for i, (msg, truth) in enumerate(TESTS, 1):
    try:
        r = check_message(msg)
        pred_type = r.get("scam_type", "None")
        pred_risk = r.get("risk", "Low")
    except Exception as e:
        print(f"{i}. ERROR: {e}")
        continue

    truth_is_scam = truth != "None"
    pred_is_scam = pred_risk in ("High", "Medium")

    if truth_is_scam == pred_is_scam:
        correct_detect += 1
    if truth_is_scam:
        scam_total += 1
        if pred_type == truth:
            correct_type += 1

    ok = (truth_is_scam == pred_is_scam) and (not truth_is_scam or pred_type == truth)
    print(f"{i:2}. {'OK ' if ok else 'BAD'} truth={truth} | got={pred_type} ({pred_risk})")
    if not ok:
        wrong.append((msg, truth, pred_type, pred_risk))
    time.sleep(1)

n = len(TESTS)
print("\n=========== RESULTS ===========")
print(f"Scam vs safe detection accuracy: {correct_detect}/{n} = {correct_detect / n * 100:.1f}%")
print(f"Scam type classification accuracy: {correct_type}/{scam_total} = {correct_type / scam_total * 100:.1f}%")

if wrong:
    print("\nWrong ones:")
    for msg, truth, pt, pr in wrong:
        print(f"- {msg[:70]}...  (expected {truth}, got {pt} / {pr})")