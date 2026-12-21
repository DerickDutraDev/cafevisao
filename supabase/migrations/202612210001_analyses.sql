create schema if not exists cafevisao;
create table if not exists cafevisao.analyses (
    id uuid primary key,
    owner_id uuid not null references auth.users(id) on delete cascade,
    created_at timestamptz not null default now(),
    species text not null check (species in ('arabica','conilon')),
    soil_ph numeric check (soil_ph between 0 and 14),
    image bytea not null,
    status text not null default 'pending' check (status in ('pending','completed','inconclusive','failed')),
    diagnosis text, confidence double precision, recommendation text
);
create index if not exists analyses_owner_date on cafevisao.analyses(owner_id,created_at desc);
create index if not exists pending_analyses on cafevisao.analyses(created_at) where status='pending';
revoke all on schema cafevisao from public, anon, authenticated;
