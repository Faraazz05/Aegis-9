import { useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';
import * as d3 from 'd3';
import config from '@/config/config';
import apiClient from '@/lib/api';
import socketManager from '@/lib/socket';

export default function AgentNetwork() {
  const svgRef = useRef<SVGSVGElement>(null);
  const [selectedAgent, setSelectedAgent] = useState<any>(null);
  const [networkData, setNetworkData] = useState<any>(null);

  useEffect(() => {
    loadNetworkData();

    // Subscribe to real-time agent status updates
    socketManager.on(
      config.socketEvents.receive.agentStatus,
      handleAgentStatusUpdate
    );

    return () => {
      socketManager.off(
        config.socketEvents.receive.agentStatus,
        handleAgentStatusUpdate
      );
    };
  }, []);

  useEffect(() => {
    if (networkData && svgRef.current) {
      renderNetwork();
    }
  }, [networkData]);

  const loadNetworkData = async () => {
    try {
      const response = await apiClient.get<any>(config.endpoints.agentNetwork);
      setNetworkData(response.data);
    } catch (error) {
      console.error('[AgentNetwork] Failed to load network data:', error);
    }
  };

  const handleAgentStatusUpdate = (update: any) => {
    setNetworkData((prev: any) => {
      if (!prev) return prev;
      const updatedNodes = prev.nodes.map((node: any) =>
        node.id === update.id ? { ...node, status: update.status } : node
      );
      return { ...prev, nodes: updatedNodes };
    });
  };

  const renderNetwork = () => {
    if (!svgRef.current || !networkData) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove();

    const width = svgRef.current.clientWidth;
    const height = 600;

    const simulation = d3
      .forceSimulation(networkData.nodes)
      .force(
        'link',
        d3
          .forceLink(networkData.links)
          .id((d: any) => d.id)
          .distance(150)
      )
      .force('charge', d3.forceManyBody().strength(-500))
      .force('center', d3.forceCenter(width / 2, height / 2));

    const link = svg
      .append('g')
      .selectAll('line')
      .data(networkData.links)
      .join('line')
      .attr('stroke', '#0F62FE')
      .attr('stroke-opacity', 0.3)
      .attr('stroke-width', (d: any) => d.value / 2);

    const node = svg
      .append('g')
      .selectAll('circle')
      .data(networkData.nodes)
      .join('circle')
      .attr('r', 20)
      .attr('fill', (d: any) => d.color)
      .attr('stroke', '#ffffff')
      .attr('stroke-width', 2)
      .style('cursor', 'pointer')
      .on('click', (event, d: any) => {
        setSelectedAgent(d);
      })
      .call(
        d3
          .drag<any, any>()
          .on('start', dragstarted)
          .on('drag', dragged)
          .on('end', dragended)
      );

    const label = svg
      .append('g')
      .selectAll('text')
      .data(networkData.nodes)
      .join('text')
      .text((d: any) => d.name)
      .attr('font-size', 12)
      .attr('font-family', 'IBM Plex Sans')
      .attr('fill', '#E3F2FD')
      .attr('text-anchor', 'middle')
      .attr('dy', 35)
      .style('pointer-events', 'none');

    simulation.on('tick', () => {
      link
        .attr('x1', (d: any) => d.source.x)
        .attr('y1', (d: any) => d.source.y)
        .attr('x2', (d: any) => d.target.x)
        .attr('y2', (d: any) => d.target.y);

      node.attr('cx', (d: any) => d.x).attr('cy', (d: any) => d.y);
      label.attr('x', (d: any) => d.x).attr('y', (d: any) => d.y);
    });

    function dragstarted(event: any) {
      if (!event.active) simulation.alphaTarget(0.3).restart();
      event.subject.fx = event.subject.x;
      event.subject.fy = event.subject.y;
    }

    function dragged(event: any) {
      event.subject.fx = event.x;
      event.subject.fy = event.y;
    }

    function dragended(event: any) {
      if (!event.active) simulation.alphaTarget(0);
      event.subject.fx = null;
      event.subject.fy = null;
    }
  };

  return (
    <div className="space-y-6 fade-in-up">
      <div>
        <h1 className="text-4xl font-headers font-bold text-foreground mb-2">
          Agent Network
        </h1>
        <p className="text-muted-foreground">
          Interactive visualization of agent relationships and communication
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 glass rounded-lg p-6">
          <svg ref={svgRef} className="w-full" style={{ height: '600px' }} />
        </div>

        <div className="glass rounded-lg p-6">
          <h3 className="text-lg font-headers font-semibold text-foreground mb-4">
            {selectedAgent ? 'Agent Details' : 'Select an Agent'}
          </h3>

          {selectedAgent ? (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-4"
            >
              <div
                className="w-16 h-16 rounded-lg flex items-center justify-center mx-auto"
                style={{
                  backgroundColor: `${selectedAgent.color}20`,
                  border: `2px solid ${selectedAgent.color}`,
                }}
              >
                <div
                  className="w-8 h-8 rounded-full"
                  style={{ backgroundColor: selectedAgent.color }}
                />
              </div>

              <div className="text-center">
                <h4 className="text-xl font-headers font-bold text-foreground mb-1">
                  {selectedAgent.name}
                </h4>
                <p className="text-sm text-muted-foreground mb-4">
                  {
                    config.agents[
                      selectedAgent.id as keyof typeof config.agents
                    ]?.role
                  }
                </p>
              </div>

              <div className="bg-secondary/30 rounded-lg p-4">
                <p className="text-sm text-foreground">
                  {
                    config.agents[
                      selectedAgent.id as keyof typeof config.agents
                    ]?.description
                  }
                </p>
              </div>

              <div>
                <h5 className="text-sm font-semibold text-foreground mb-2">
                  Recent Actions
                </h5>
                <div className="space-y-2">
                  {[1, 2, 3].map((i) => (
                    <div
                      key={i}
                      className="text-xs text-muted-foreground p-2 bg-secondary/20 rounded"
                    >
                      Processed incident analysis #{i}
                    </div>
                  ))}
                </div>
              </div>
            </motion.div>
          ) : (
            <p className="text-sm text-muted-foreground text-center mt-8">
              Click on a node to view agent details and metrics
            </p>
          )}
        </div>
      </div>
    </div>
  );
}