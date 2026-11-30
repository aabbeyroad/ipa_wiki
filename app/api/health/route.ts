import { NextResponse } from "next/server";

export function GET() {
  return NextResponse.json({ status: "ok", service: "ipa-wiki", version: "0.1.0" });
}

