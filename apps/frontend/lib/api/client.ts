import { QueryClient } from "@tanstack/react-query";
import createFetchClient from "openapi-fetch";
import createClient from "openapi-react-query";

import type { paths } from "./v1";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8001";

const fetchClient = createFetchClient<paths>({
  baseUrl: API_BASE_URL,
});

const client = createClient(fetchClient);

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
    },
  },
});

export {
  API_BASE_URL,
  client,
  fetchClient,
  queryClient,
};
