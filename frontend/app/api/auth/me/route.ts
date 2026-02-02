/** API route to get current session and access token. */
import { getSession, getAccessToken } from "@auth0/nextjs-auth0";
import { NextResponse } from "next/server";

export async function GET() {
  const session = await getSession();
  if (!session) {
    return NextResponse.json({ error: "Not authenticated" }, { status: 401 });
  }

  // Get access token with API audience
  const audience = process.env.AUTH0_AUDIENCE || process.env.NEXT_PUBLIC_AUTH0_AUDIENCE;
  const accessToken = await getAccessToken({
    audience: audience || undefined,
  });
  
  return NextResponse.json({
    user: session.user,
    accessToken: accessToken || null,
  });
}
