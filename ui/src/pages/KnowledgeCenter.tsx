/**
 * KnowledgeCenter - SOP and Incident Knowledge Search
 * Centralized knowledge base for SOPs, procedures, and best practices
 */
import { useEffect } from 'react';
import { useState } from 'react';
import { Search, FileText, BookOpen, Download } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import config from '@/config/config';
import apiClient from '@/lib/api';

interface KnowledgeItem {
  id: string;
  title: string;
  category: string;
  description: string;
  content: string;
  tags: string[];
  lastUpdated: string;
  version: string;
}



export default function KnowledgeCenter() {
  const [searchQuery, setSearchQuery] = useState('');
  const [results, setResults] = useState<KnowledgeItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedItem, setSelectedItem] = useState<KnowledgeItem | null>(null);
  useEffect(() => {
  preloadKnowledge();
}, []);

  const preloadKnowledge = async () => {
  try {
    setLoading(true);
    const response = await apiClient.get<any>(config.endpoints.KnowledgegeAll);
    setResults(response.results || response.data || []);
  } catch (error) {
    console.error('[KnowledgeCenter] Failed to preload knowledge:', error);
  } finally {
    setLoading(false);
  }
  };
  const searchKnowledge = async () => {
    if (!searchQuery.trim()) return;

    try {
      setLoading(true);
      // TODO: Integrate with IBM watsonx for intelligent knowledge retrieval
      const data = await apiClient.get<any>(config.endpoints.knowledgeSearch, {
        q: searchQuery,
      });
      setResults(data.results || data.data || []);
    } catch (error) {
      console.error('[KnowledgeCenter] Failed to search knowledge base:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadSOP = async (id: string) => {
    try {
      // TODO: Connect to LangFlow for context-aware SOP recommendations
      const data = await apiClient.get(config.endpoints.knowledgeSOPs(id));
      setSelectedItem(data as KnowledgeItem);
    } catch (error) {
      console.error('[KnowledgeCenter] Failed to load SOP:', error);
    }
  };

  return (
    <div className="space-y-6 fade-in-up">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
            Knowledge Center
          </h1>
          <p className="text-muted-foreground">
            Search SOPs, procedures, and best practices
          </p>
        </div>

        <Button variant="outline" className="gap-2">
          <BookOpen className="w-4 h-4" />
          Browse All
        </Button>
      </div>

      {/* Search */}
      <div className="flex items-center gap-2">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <Input
            placeholder="Search knowledge base (e.g., 'power outage procedure')..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && searchKnowledge()}
            className="pl-10"
          />
        </div>
        <Button onClick={searchKnowledge} disabled={loading}>
          {loading ? 'Searching...' : 'Search'}
        </Button>
      </div>

      {/* Results Grid */}
      {selectedItem ? (
        <Card className="glass p-8">
          <div className="flex items-start justify-between mb-6">
            <div>
              <h2 className="text-3xl font-headers font-bold text-foreground mb-2">
                {selectedItem.title}
              </h2>
              <p className="text-muted-foreground">{selectedItem.category}</p>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" className="gap-2">
                <Download className="w-4 h-4" />
                Download PDF
              </Button>
              <Button variant="ghost" onClick={() => setSelectedItem(null)}>
                Close
              </Button>
            </div>
          </div>

          <div className="flex flex-wrap gap-2 mb-6">
            {selectedItem.tags.map((tag) => (
              <Badge key={tag} variant="outline">
                {tag}
              </Badge>
            ))}
          </div>

          <div className="prose prose-invert max-w-none">
            <p className="text-foreground mb-6">{selectedItem.description}</p>
            <div className="bg-secondary/30 rounded-lg p-6">
              <pre className="text-sm text-foreground whitespace-pre-wrap">
                {selectedItem.content}
              </pre>
            </div>
          </div>

          <div className="flex items-center gap-4 mt-6 pt-6 border-t border-border text-sm text-muted-foreground">
            <span>Version: {selectedItem.version}</span>
            <span>•</span>
            <span>Last Updated: {selectedItem.lastUpdated}</span>
          </div>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {results.map((item) => (
            <Card
              key={item.id}
              className="glass p-6 cursor-pointer hover:border-primary transition-colors"
              onClick={() => loadSOP(item.id)}
            >
              <div className="flex items-start gap-3 mb-4">
                <FileText className="w-6 h-6 text-primary flex-shrink-0" />
                <div className="flex-1">
                  <h3 className="text-lg font-headers font-semibold text-foreground mb-1">
                    {item.title}
                  </h3>
                  <p className="text-sm text-muted-foreground">{item.category}</p>
                </div>
              </div>

              <p className="text-sm text-foreground mb-4 line-clamp-3">
                {item.description}
              </p>

              <div className="flex flex-wrap gap-1 mb-4">
                {item.tags.slice(0, 3).map((tag) => (
                  <Badge key={tag} variant="outline" className="text-xs">
                    {tag}
                  </Badge>
                ))}
              </div>

              <p className="text-xs text-muted-foreground">
                Updated: {item.lastUpdated}
              </p>
            </Card>
          ))}
        </div>
      )}

      {results.length === 0 && !loading && searchQuery && (
        <div className="text-center py-12 glass rounded-lg">
          <p className="text-muted-foreground">
            No knowledge items found. Try a different search term.
          </p>
        </div>
      )}

      {!searchQuery && results.length === 0 && (
        <div className="text-center py-12 glass rounded-lg">
          <BookOpen className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
          <p className="text-muted-foreground">
            Enter a search term to find SOPs and procedures
          </p>
        </div>
      )}
    </div>
  );
}
