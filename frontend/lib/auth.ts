/** Auth0 helper functions. */
import { getSession } from "@auth0/nextjs-auth0";
import { redirect } from "next/navigation";

export async function getAccessToken(): Promise<string | null> {
  const session = await getSession();
  return session?.accessToken || null;
}

export async function requireAuth() {
  const session = await getSession();
  if (!session) {
    redirect("/api/auth/login");
  }
  return session;
}
