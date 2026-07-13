create extension if not exists pgcrypto;

create or replace function public.set_updated_at()
returns trigger
language plpgsql
security invoker
set search_path = ''
as $$
begin
    new.updated_at = now();
    return new;
end;
$$;

create table if not exists public.scripts (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    title text not null,
    description text not null default '',
    category text not null default '',
    language text not null default 'PowerShell',
    tags text not null default '',
    code text not null,
    is_favorite boolean not null default false,
    requires_admin boolean not null default false,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table if not exists public.documents (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    title text not null,
    description text not null default '',
    tags text not null default '',
    content text not null default '',
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table if not exists public.workspaces (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    name text not null,
    description text not null default '',
    tags text not null default '',
    content text not null default '',
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table if not exists public.vault_items (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    title text not null,
    item_type text not null default 'Otro',
    username text not null default '',
    notes text not null default '',
    ciphertext text not null,
    salt text not null,
    nonce text not null,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

do $$
declare table_name text;
begin
    foreach table_name in array array['scripts','documents','workspaces','vault_items']
    loop
        execute format('alter table public.%I enable row level security', table_name);

        execute format('drop policy if exists "read_own_%1$s" on public.%1$I', table_name);
        execute format(
            'create policy "read_own_%1$s" on public.%1$I for select to authenticated '
            'using ((select auth.uid()) = user_id)', table_name
        );

        execute format('drop policy if exists "insert_own_%1$s" on public.%1$I', table_name);
        execute format(
            'create policy "insert_own_%1$s" on public.%1$I for insert to authenticated '
            'with check ((select auth.uid()) = user_id)', table_name
        );

        execute format('drop policy if exists "update_own_%1$s" on public.%1$I', table_name);
        execute format(
            'create policy "update_own_%1$s" on public.%1$I for update to authenticated '
            'using ((select auth.uid()) = user_id) '
            'with check ((select auth.uid()) = user_id)', table_name
        );

        execute format('drop policy if exists "delete_own_%1$s" on public.%1$I', table_name);
        execute format(
            'create policy "delete_own_%1$s" on public.%1$I for delete to authenticated '
            'using ((select auth.uid()) = user_id)', table_name
        );

        execute format('drop trigger if exists set_updated_at_%1$s on public.%1$I', table_name);
        execute format(
            'create trigger set_updated_at_%1$s before update on public.%1$I '
            'for each row execute function public.set_updated_at()', table_name
        );

        execute format(
            'create index if not exists %1$s_user_idx on public.%1$I(user_id)',
            table_name
        );
    end loop;
end;
$$;
