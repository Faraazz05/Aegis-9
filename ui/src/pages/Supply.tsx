/**
 * Supply - Inventory and Procurement Manager
 * Manages parts search, stock status, reservations, and vendor selection
 */

import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Search, Package, DollarSign, Truck, AlertTriangle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import config from '@/config/config';
import apiClient from '@/lib/api';

interface InventoryItem {
  id: string;
  name: string;
  partNumber: string;
  stockLevel: number;
  minStock: number;
  unit: string;
  price: number;
  vendor: string;
  location: string;
  lastRestocked?: string;
}

export default function Supply() {
  const [inventory, setInventory] = useState<InventoryItem[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadInventory();
  }, []);

  const loadInventory = async () => {
    try {
      setLoading(true);
      // TODO: Integrate with IBM watsonx for predictive inventory management
      const url = searchQuery 
        ? `${config.endpoints.inventorySearch}?query=${encodeURIComponent(searchQuery)}`
        : config.endpoints.inventorySearch;
      const response = await apiClient.get<any>(url);
      setInventory(response.items || response.data || []);
    } catch (error) {
      console.error('[Supply] Failed to load inventory:', error);
    } finally {
      setLoading(false);
    }
  };

  const reserveItem = async (itemId: string, quantity: number) => {
    try {
      // TODO: Connect to LangFlow for automated procurement workflows
      await apiClient.post(config.endpoints.inventoryReserve, {
        itemId,
        quantity,
      });
      await loadInventory();
    } catch (error) {
      console.error('[Supply] Failed to reserve item:', error);
    }
  };

  const getCostEstimate = async (items: { itemId: string; quantity: number }[]) => {
    try {
      const data = await apiClient.post(config.endpoints.inventoryCostEstimate, { items });
      return data;
    } catch (error) {
      console.error('[Supply] Failed to get cost estimate:', error);
      return null;
    }
  };

  const isLowStock = (item: InventoryItem) => item.stockLevel <= item.minStock;

  return (
    <div className="space-y-6 fade-in-up">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
            Supply - Inventory Management
          </h1>
          <p className="text-muted-foreground">
            Track stock levels, reservations, and procurement
          </p>
        </div>

        <div className="flex gap-2">
          <Button className="gap-2">
            <Package className="w-4 h-4" />
            New Order
          </Button>
          <Link to="/scheduler">
            <Button variant="outline">
              Continue to Scheduler
            </Button>
          </Link>
        </div>
      </div>

      {/* Search */}
      <div className="flex items-center gap-2">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <Input
            placeholder="Search parts by name or number..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && loadInventory()}
            className="pl-10"
          />
        </div>
        <Button onClick={loadInventory}>Search</Button>
      </div>

      {/* Inventory Grid */}
      {loading ? (
        <div className="text-center py-12">
          <p className="text-muted-foreground">Loading inventory...</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {inventory.map((item) => (
            <Card key={item.id} className="glass p-6">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h3 className="text-lg font-headers font-semibold text-foreground mb-1">
                    {item.name}
                  </h3>
                  <p className="text-sm text-muted-foreground">
                    Part #: {item.partNumber}
                  </p>
                </div>
                {isLowStock(item) && (
                  <AlertTriangle className="w-5 h-5 text-warning" />
                )}
              </div>

              <div className="space-y-2 mb-4">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-muted-foreground">Stock Level:</span>
                  <Badge variant={isLowStock(item) ? 'destructive' : 'default'}>
                    {item.stockLevel} {item.unit}
                  </Badge>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-muted-foreground">Min Stock:</span>
                  <span className="text-foreground">{item.minStock} {item.unit}</span>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-muted-foreground">Price:</span>
                  <span className="text-foreground flex items-center gap-1">
                    <DollarSign className="w-3 h-3" />
                    {item.price.toFixed(2)}
                  </span>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-muted-foreground">Vendor:</span>
                  <span className="text-foreground flex items-center gap-1">
                    <Truck className="w-3 h-3" />
                    {item.vendor}
                  </span>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-muted-foreground">Location:</span>
                  <span className="text-foreground">{item.location}</span>
                </div>
              </div>

              {item.lastRestocked && (
                <p className="text-xs text-muted-foreground mb-4">
                  Last restocked: {item.lastRestocked}
                </p>
              )}

              <div className="flex gap-2">
                <Button
                  size="sm"
                  variant="outline"
                  className="flex-1"
                  onClick={() => reserveItem(item.id, 1)}
                >
                  Reserve
                </Button>
                <Button size="sm" className="flex-1">
                  Order More
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      {inventory.length === 0 && !loading && (
        <div className="text-center py-12 glass rounded-lg">
          <p className="text-muted-foreground">No inventory items found</p>
        </div>
      )}
    </div>
  );
}
