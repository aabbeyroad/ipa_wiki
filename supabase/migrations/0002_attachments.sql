create table public.attachments (
  id uuid primary key default gen_random_uuid(),
  document_id uuid not null references public.documents(id) on delete cascade,
  source_url text not null unique,
  file_name text not null,
  file_extension text not null,
  mime_type text,
  byte_size bigint,
  checksum text,
  extraction_status text not null default 'pending'
    check (extraction_status in ('pending', 'extracting', 'indexed', 'needs_ocr', 'failed', 'encrypted')),
  extracted_text text not null default '',
  page_count integer,
  sheet_names text[] not null default '{}',
  used_ocr boolean not null default false,
  extraction_warnings jsonb not null default '[]'::jsonb,
  error_message text,
  extractor_version text,
  processed_at timestamptz,
  created_at timestamptz not null default now(),
  search_text tsvector generated always as (
    to_tsvector('simple', coalesce(file_name, '') || ' ' || coalesce(extracted_text, ''))
  ) stored
);

create index attachments_document_idx on public.attachments (document_id);
create index attachments_status_idx on public.attachments (extraction_status, created_at);
create index attachments_search_idx on public.attachments using gin (search_text);

alter table public.attachments enable row level security;
create policy "Indexed attachments are readable" on public.attachments
  for select using (extraction_status = 'indexed');

comment on table public.attachments is 'PDF, HWP/HWPX, XLS/XLSX 공개 첨부파일 추출 결과';

