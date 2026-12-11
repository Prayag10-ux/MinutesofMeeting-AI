
import os
import uuid
from datetime import date, datetime

import streamlit as st
from supabase import create_client


def get_supabase():
    """Create a Supabase client using server-side secrets."""
    try:
        url = st.secrets.get("SUPABASE_URL") or os.getenv("SUPABASE_URL")
        key = st.secrets.get("SUPABASE_KEY") or os.getenv("SUPABASE_KEY")

        if not url or not key:
            raise RuntimeError("Supabase credentials are missing.")

        return create_client(url, key)

    except Exception as e:
        raise RuntimeError(f"Supabase connection failed: {e}")


def upload_file(bucket, file_bytes, original_name, content_type):
    """Upload a file to a private Supabase Storage bucket."""
    client = get_supabase()

    extension = os.path.splitext(original_name)[1]
    storage_path = f"{uuid.uuid4().hex}{extension}"

    client.storage.from_(bucket).upload(
        path=storage_path,
        file=file_bytes,
        file_options={
            "content-type": content_type,
            "upsert": "false"
        }
    )

    return storage_path


def save_meeting(meeting_data):
    """Insert meeting metadata and AI-generated minutes into Supabase."""
    client = get_supabase()

    result = client.table("meetings").insert(meeting_data).execute()

    if not result.data:
        raise RuntimeError("Meeting record was not saved.")

    return result.data[0]
