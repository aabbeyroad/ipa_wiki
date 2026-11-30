import { NextResponse } from "next/server";
import { RSS_SOURCES } from "@/lib/site-data";

export function GET() {
  return NextResponse.json({
    count: RSS_SOURCES.length,
    sources: RSS_SOURCES.map((source) => ({
      ...source,
      url: `https://www.icpa.or.kr/article/rssFeed.do?boardKey=${source.boardKey}`,
    })),
  });
}

