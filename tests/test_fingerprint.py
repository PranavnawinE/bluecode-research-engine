from storage.research_repository import create_evidence_fingerprint

evidence_text = (
    "TechFlow Solutions is expanding its sales operations "
    "and is currently hiring five Sales Development Representatives "
    "and two Sales Managers to support its growing customer "
    "acquisition team."
)

fingerprint_1 = create_evidence_fingerprint(
    "sales_hiring",
    evidence_text
)

fingerprint_2 = create_evidence_fingerprint(
    "sales_hiring",
    evidence_text
)

print("Fingerprint 1:", fingerprint_1)
print("Fingerprint 2:", fingerprint_2)

assert fingerprint_1 == fingerprint_2

print("\nFingerprint consistency test passed!")

from storage.supabase_client import get_supabase_client

supabase = get_supabase_client()

response = (
    supabase.table("evidence_items")
    .select("id, evidence_type, evidence_text, fingerprint")
    .eq("evidence_type", "sales_hiring")
    .execute()
)

print("\nDATABASE FINGERPRINT COMPARISON")

match_count = 0
mismatch_count = 0

for record in response.data:

    generated = create_evidence_fingerprint(
        record["evidence_type"],
        record["evidence_text"]
    )

    matches = record["fingerprint"] == generated

    if matches:
        match_count += 1
    else:
        mismatch_count += 1

    print("\nID:", record["id"])
    print("Match:", matches)
    print("Stored fingerprint:", record["fingerprint"])
    print("Generated fingerprint:", generated)
    print("Evidence text:", repr(record["evidence_text"]))

print("\nSUMMARY")
print("Matching:", match_count)
print("Mismatching:", mismatch_count)
