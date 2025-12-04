import { useParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { issuesAPI, bidsAPI } from '../services/api'
import { useAuth } from '../hooks/useAuth'
import { useState } from 'react'
import { toast } from 'react-hot-toast'

export default function IssueDetail() {
  const { id } = useParams()
  const { user } = useAuth()
  const queryClient = useQueryClient()

  const [bidAmount, setBidAmount] = useState('')
  const [timelineDays, setTimelineDays] = useState('')
  const [bidDescription, setBidDescription] = useState('')

  const { data: issueRes, isLoading } = useQuery(['issue', id], () =>
    issuesAPI.get(id).then((r) => r.data),
  )

  const { data: bidsRes } = useQuery(['bids', id], () =>
    bidsAPI.list(id).then((r) => r.data),
  )

  const placeBidMutation = useMutation(
    () =>
      bidsAPI.create({
        issue_id: Number(id),
        amount: Number(bidAmount),
        timeline_days: Number(timelineDays),
        description: bidDescription,
      }),
    {
      onSuccess: () => {
        toast.success('Bid placed!')
        queryClient.invalidateQueries(['bids', id])
        setBidAmount('')
        setTimelineDays('')
        setBidDescription('')
      },
    },
  )

  const acceptBidMutation = useMutation(
    (bidId) => bidsAPI.accept(bidId),
    {
      onSuccess: () => {
        toast.success('Bid accepted!')
        queryClient.invalidateQueries(['issue', id])
        queryClient.invalidateQueries(['bids', id])
      },
    },
  )

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-white"></div>
      </div>
    )
  }

  const issue = issueRes
  const bids = bidsRes?.bids || []

  const canBid = user && user.role === 'worker'
  const canAccept = user && user.role === 'citizen' && user.id === issue.citizen.id

  return (
    <div className="text-white max-w-4xl mx-auto">
      <div className="bg-white/10 backdrop-blur-xl rounded-2xl p-8 border border-white/20 mb-8">
        <div className="flex justify-between items-start mb-4">
          <div>
            <h1 className="text-3xl font-bold mb-2">{issue.title}</h1>
            <p className="text-white/80 mb-2">{issue.description}</p>
            <p className="text-sm text-blue-100">
              {issue.location.address}{' '}
              · Lat: {issue.location.latitude.toFixed(3)} · Lon:{' '}
              {issue.location.longitude.toFixed(3)}
            </p>
          </div>
          <div className="text-right">
            <div className="px-3 py-1 rounded-full bg-green-500/20 text-green-200 text-xs font-semibold mb-2">
              {issue.category}
            </div>
            <div className="px-3 py-1 rounded-full bg-white/10 text-white text-xs font-semibold">
              Status: {issue.status}
            </div>
          </div>
        </div>
      </div>

      {/* Bids list */}
      <div className="grid md:grid-cols-3 gap-6">
        <div className="md:col-span-2 bg-white/10 backdrop-blur-xl rounded-2xl p-6 border border-white/20">
          <h2 className="text-xl font-semibold mb-4">Bids</h2>
          {bids.length === 0 && (
            <p className="text-white/70 text-sm">No bids yet.</p>
          )}
          <div className="space-y-4">
            {bids.map((bid) => (
              <div
                key={bid.id}
                className="flex justify-between items-center bg-white/5 rounded-xl px-4 py-3"
              >
                <div>
                  <p className="font-semibold">{bid.worker.name}</p>
                  <p className="text-sm text-white/70">
                    ₹{bid.amount} · {bid.timeline_days} day(s)
                  </p>
                  <p className="text-xs text-white/60 mt-1">
                    {bid.description}
                  </p>
                </div>
                {canAccept && issue.status === 'open' && (
                  <button
                    onClick={() => acceptBidMutation.mutate(bid.id)}
                    className="px-4 py-2 bg-white text-blue-600 rounded-lg text-sm font-semibold hover:bg-opacity-90"
                  >
                    Accept
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Bid form */}
        <div className="bg-white/10 backdrop-blur-xl rounded-2xl p-6 border border-white/20">
          <h2 className="text-xl font-semibold mb-4">
            {canBid ? 'Place a bid' : 'Bidding'}
          </h2>

          {!canBid && (
            <p className="text-sm text-white/70">
              Only workers can place bids. Login as worker.
            </p>
          )}

          {canBid && (
            <form
              onSubmit={(e) => {
                e.preventDefault()
                placeBidMutation.mutate()
              }}
              className="space-y-3"
            >
              <div>
                <label className="text-sm text-white/80 block mb-1">
                  Amount (₹)
                </label>
                <input
                  type="number"
                  min="1"
                  required
                  value={bidAmount}
                  onChange={(e) => setBidAmount(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
                />
              </div>

              <div>
                <label className="text-sm text-white/80 block mb-1">
                  Timeline (days)
                </label>
                <input
                  type="number"
                  min="1"
                  required
                  value={timelineDays}
                  onChange={(e) => setTimelineDays(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
                />
              </div>

              <div>
                <label className="text-sm text-white/80 block mb-1">
                  Description
                </label>
                <textarea
                  rows="3"
                  value={bidDescription}
                  onChange={(e) => setBidDescription(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
                  placeholder="Describe how you will fix this issue..."
                />
              </div>

              <button
                type="submit"
                disabled={placeBidMutation.isLoading}
                className="w-full py-2 bg-white text-blue-600 rounded-lg font-semibold hover:bg-opacity-90 disabled:opacity-60"
              >
                {placeBidMutation.isLoading ? 'Placing...' : 'Place Bid'}
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  )
}
