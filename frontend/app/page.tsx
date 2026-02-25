"use client";

import { useState } from "react";
import {
  Container,
  Typography,
  TextField,
  Button,
  Box,
  List,
  ListItem,
  Link
} from "@mui/material";

export default function Home() {
  const [query, setQuery] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState<any[]>([]);

  const search = async () => {
    const res = await fetch(`${process.env.NEXT_PUBLIC_API}/search`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query })
    });

    const data = await res.json();
    setAnswer(data.answer);
    setSources(data.sources);
  };

  return (
    <Container maxWidth="md">
      <Typography variant="h4" mt={5}>
        AI Company Drive Search
      </Typography>

      <Box mt={3} display="flex" gap={2}>
        <TextField
          fullWidth
          label="Cari data perusahaan..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <Button variant="contained" onClick={search}>
          Search
        </Button>
      </Box>

      <Box mt={5}>
        <Typography variant="h6">Answer:</Typography>
        <Typography>{answer}</Typography>
      </Box>

      <Box mt={3}>
        <Typography variant="h6">Sources:</Typography>
        <List>
          {sources.map((s, i) => (
            <ListItem key={i}>
              <Link
                href={`http://localhost:8000/storage/${s.file}`}
                target="_blank"
              >
                {s.file} (Page: {s.page})
              </Link>
            </ListItem>
          ))}
        </List>
      </Box>
    </Container>
  );
}