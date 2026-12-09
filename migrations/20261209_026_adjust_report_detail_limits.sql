alter table public.content_reports
    drop constraint content_reports_details_check;

create function public.validate_content_report_details()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
    if pg_catalog.char_length(new.details) > 255
        or (new.reason_code = 'other' and
            coalesce(pg_catalog.char_length(pg_catalog.btrim(new.details)), 0) < 3)
    then
        raise check_violation using message = 'Invalid report details length';
    end if;
    return new;
end;
$$;

-- Existing reports can still be reviewed without rewriting their submitted details.
create trigger validate_content_report_details
before insert or update of details, reason_code on public.content_reports
for each row execute function public.validate_content_report_details();
