alter table public.content_reports
    drop constraint content_reports_reason_code_check,
    add constraint content_reports_reason_code_check check (
        reason_code in (
            'harassment', 'hate_speech', 'sexual_content', 'explicit_content',
            'violence', 'spam', 'copyright', 'impersonation', 'other'
        )
        and (reason_code <> 'explicit_content' or target_type = 'work')
    );
