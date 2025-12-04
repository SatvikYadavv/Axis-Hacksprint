import { useState } from 'react'
import { useMutation, useQueryClient } from 'react-query'
import { bidsAPI } from '../services/api'
import { toast } from 'react-hot-toast'
import { useAuth } from '../hooks/useAuth'

export default function BidForm({ issueId }) {
  const { user } = useAuth()
  const queryClient = useQueryClient()
  const [amount, setAmount] = useState('')
  const [timelineDays, setTimelineDays] = useState('')
  const [description, setDescription] = useState('')

  const { mutate, isLoading } = useMutation(
    () =>
      bidsAPI.create({
        issue_id: Number(issueId),
        amount: Number(amount),
        timeline_days: Number(timelineDays),
        description,
      }),
    {
      onSuccess: () => {
        toast.success('Bid placed!')
        queryClient.invalidateQueries(['bids', issueId])
        setAmount('')
        setTimelineDays('')
        setDescription('')
      },
    },
  )

  if (!user || user.role !== 'worker') {
    return (
      <p className="text-sm text-white/70">
        Only workers can place bids. Please login as a worker.
      </p>
    )
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    mutate()
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-3">
      <div>
        <label className="text-sm text-white/80 block mb-1">Amount (₹)</label>
        <input
          type="number"
          min="1"
          required
          value={amount}
          onChange={(e) => setAmount(e.target.value)}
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
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          className="w-full px-3 py-2 rounded-lg bg-white/10 border border-white/30 text-white outline-none"
          placeholder="Describe how you will fix this issue..."
        />
      </div>

      <button
        type="submit"
        disabled={isLoading}
        className="w-full py-2 bg-white text-blue-600 rounded-lg font-semibold hover:bg-opacity-90 disabled:opacity-60"
      >
        {isLoading ? 'Placing...' : 'Place Bid'}
      </button>
    </form>
  )
}
