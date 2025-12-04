import { useQuery } from 'react-query'
import { issuesAPI, bidsAPI } from '../services/api'
import { useAuth } from '../hooks/useAuth'

export default function WorkerDashboard() {
  const { user } = useAuth()

  const { data: issuesRes } = useQuery(['issues'], () =>
    issuesAPI.list().then((r) => r.data),
  )

  const openIssues = issuesRes?.issues || []

  const { data: myBidsRes } = useQuery(
    ['my-bids', user?.id],
    async () => {
      // naive: fetch all bids for all issues and filter by worker in frontend if needed
      // better: create /api/worker/bids in backend later
      const all = await Promise.all(
        openIssues.map((i) => bidsAPI.list(i.id).then((r) => r.data.bids)),
      )
      const flat = all.flat()
      return flat.filter((b) => b.worker.id === user.id)
    },
    {
      enabled: !!user && openIssues.length > 0,
    },
  )

  return (
    <div className="text-white">
      <h1 className="text-3xl font-bold mb-6">Worker Dashboard</h1>

      <section className="mb-10">
        <h2 className="text-xl font-semibold mb-3">Open Issues Near You</h2>
        <div className="grid md:grid-cols-2 gap-4">
          {openIssues.map((issue) => (
            <div
              key={issue.id}
              className="bg-white/10 backdrop-blur-xl p-4 rounded-xl border border-white/20"
            >
              <h3 className="font-semibold mb-1">{issue.title}</h3>
              <p className="text-sm text-white/70 mb-1">{issue.category}</p>
              <p className="text-xs text-white/60 mb-3">
                Status: {issue.status}
              </p>
              <a
                href={`/issues/${issue.id}`}
                className="text-sm text-blue-200 underline"
              >
                View & bid
              </a>
            </div>
          ))}
          {openIssues.length === 0 && (
            <p className="text-sm text-white/70">No open issues right now.</p>
          )}
        </div>
      </section>

      <section>
        <h2 className="text-xl font-semibold mb-3">My Bids</h2>
        <div className="space-y-3">
          {myBidsRes?.map((bid) => (
            <div
              key={bid.id}
              className="bg-white/10 backdrop-blur-xl p-4 rounded-xl border border-white/20 flex justify-between"
            >
              <div>
                <p className="font-semibold text-sm">
                  Issue #{bid.issue_id} · ₹{bid.amount}
                </p>
                <p className="text-xs text-white/60">
                  {bid.timeline_days} day(s) · {bid.description}
                </p>
              </div>
              <span className="text-xs px-2 py-1 rounded-full bg-white/10">
                {bid.status}
              </span>
            </div>
          ))}
          {(!myBidsRes || myBidsRes.length === 0) && (
            <p className="text-sm text-white/70">
              You have not placed any bids yet.
            </p>
          )}
        </div>
      </section>
    </div>
  )
}
