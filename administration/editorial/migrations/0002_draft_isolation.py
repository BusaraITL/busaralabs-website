"""Synthetic-only PostgreSQL policy experiment. NOLOGIN roles are test prerequisites."""

from django.db import migrations

FORWARD = """
REVOKE ALL ON TABLE editorial_revision, editorial_draftevent FROM PUBLIC;
GRANT SELECT, INSERT ON TABLE editorial_revision TO demo_content, demo_privacy;
GRANT USAGE ON SEQUENCE editorial_revision_id_seq TO demo_content, demo_privacy;
GRANT SELECT ON TABLE editorial_draftevent TO demo_auditor;

ALTER TABLE editorial_revision ENABLE ROW LEVEL SECURITY;
CREATE POLICY content_only ON editorial_revision TO demo_content
    USING (page IN ('home', 'about', 'solutions', 'products', 'careers', 'doctrine'));
CREATE POLICY legal_only ON editorial_revision TO demo_privacy
    USING (page IN ('privacy', 'terms', 'cookies', 'disclaimer'));

CREATE FUNCTION public.record_demo_draft() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    INSERT INTO public.editorial_draftevent (principal, revision_id, recorded)
    VALUES (current_setting('role'), NEW.id, clock_timestamp());
    RETURN NEW;
END;
$$;
REVOKE ALL ON FUNCTION public.record_demo_draft() FROM PUBLIC;
CREATE TRIGGER record_demo_draft AFTER INSERT ON editorial_revision
    FOR EACH ROW EXECUTE FUNCTION public.record_demo_draft();
"""

REVERSE = """
DROP TRIGGER record_demo_draft ON editorial_revision;
DROP FUNCTION public.record_demo_draft();
DROP POLICY content_only ON editorial_revision;
DROP POLICY legal_only ON editorial_revision;
ALTER TABLE editorial_revision DISABLE ROW LEVEL SECURITY;
REVOKE SELECT, INSERT ON TABLE editorial_revision FROM demo_content, demo_privacy;
REVOKE USAGE ON SEQUENCE editorial_revision_id_seq FROM demo_content, demo_privacy;
REVOKE SELECT ON TABLE editorial_draftevent FROM demo_auditor;
"""


class Migration(migrations.Migration):
    dependencies = [("editorial", "0001_initial")]
    operations = [migrations.RunSQL(FORWARD, REVERSE)]
