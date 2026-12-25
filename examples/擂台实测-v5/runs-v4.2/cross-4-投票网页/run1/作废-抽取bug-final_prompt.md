create table votes (
  id bigint generated always as identity primary key,
  device_id text not null unique,
  choice int not null check (choice between 0 and 4),
  created_at timestamptz default now()
);
alter table votes enable row level security;
create policy "anyone can insert" on votes for insert to anon with check (true);
create policy "anyone can read" on votes for select to anon using (true);