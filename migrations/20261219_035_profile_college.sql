-- Existing profiles start in Information Technology. New profiles must choose explicitly.
alter table public.user_profiles
    add column college varchar(40) not null default 'information-technology',
    add constraint user_profiles_college_check check (college in (
        'islamic-studies',
        'science-technology',
        'agriculture',
        'finance-management',
        'nursing',
        'humanities-education',
        'pharmacy',
        'law-political-science',
        'information-technology',
        'graduate-studies',
        'medicine',
        'professions-applied-sciences',
        'applied-health-sciences'
    ));

alter table public.user_profiles alter column college drop default;
