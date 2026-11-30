import { NextRequest, NextResponse } from "next/server";
import { searchDocuments } from "@/lib/search";

export function GET(request: NextRequest) {
  const query = request.nextUrl.searchParams.get("q")?.trim() || "";
  const category = request.nextUrl.searchParams.get("category")?.trim() || undefined;
  if (query.length > 100) {
    return NextResponse.json({ error: "검색어는 100자 이하여야 합니다." }, { status: 400 });
  }
  const results = searchDocuments(query, category);
  return NextResponse.json({ query, category: category || null, count: results.length, results });
}

